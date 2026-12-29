"""Libra R3 first-board loader. Writes only on explicit local confirmation."""
from pathlib import Path
import hashlib, os, sys, zipfile
from io import BytesIO
from pyocd.core.session import Session
from pyocd.probe.jlink_probe import JLinkProbe
from pyocd.flash.file_programmer import FileProgrammer
from intelhex import IntelHex
ROOT = Path(__file__).resolve().parent
PACK = ROOT / "Puya.PY32F0xx_DFP.1.2.8.pack"
FW = ROOT.parent / "R3_打样前检查" / "FW"
BASE = 0x08000000
def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)
def check_file(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest()==digest, "文件校验失败，请恢复原文件 "+str(path))
    return data
def main():
    os.chdir(ROOT)
    print("星轨钟 R3   |   PY32F030K28T6   |   J-Link SWD 100 kHz")
    print("使用 FW 原版。仅适合本项目 64 KB 型号，请核对芯片丝印。")
    check_file(PACK, "bb434a82e1a07973b3dcd9045a21748fa390b14c36fc90b9d27b4d005b65b566")
    with zipfile.ZipFile(PACK) as z:
        require(z.testzip() is None and "CMSIS/Flash/PY061xx_64.FLM" in z.namelist(), "器件包不完整")
    data = check_file(FW/"libra.bin", "bdf72100716577ca2f576917107c0b674dcc18da4cd4cfe64f8b94b97278cd94")
    check_file(FW/"libra.hex", "8b0f85b58dd23ce74fc2ec465ff70403c3cd909b8862b5f8c2c7580b9ad690b8")
    ih = IntelHex(str(FW/"libra.hex"))
    require(ih.segments()==[(BASE,BASE+len(data))] and ih.tobinstr()==data, "BIN 与 HEX 不一致")
    probes = JLinkProbe.get_all_connected_probes()
    require(len(probes)==1, "请只连接一个 J-Link，关闭占用它的调试软件。")
    opts = {'target_override':'py32f030x8','pack':[str(PACK)],'no_config':True,
        'auto_unlock':False, 'jlink.power':False, 'jlink.non_interactive':True,
        'dap_protocol':'swd','frequency':100000,'connect_mode':'attach',
        'resume_on_disconnect':False}
    with Session(probes[0],auto_open=False,options=opts) as s:
        t=s.target
        m=t.memory_map.get_boot_memory()
        require(t.part_number.lower()=='py32f030x8' and m.start==BASE and m.length==65536, "目标配置错误")
        print("已找到 1 个 J-Link，普冉器件包与 2324 字节固件文件校验通过。")
        if '--offline' in sys.argv:
            print("离线检查完成。未打开探针、未连接或写入目标。")
            return
        print("请使用两节七号电池为主板供电，J1.1 只接 VTref 输入。")
        print("按回车检查供电和 SWD，输入其他内容退出。")
        if input("> ").strip(): return
        s.open()
        mv = s.probe._link.hardware_status.VTarget
        print(f"J-Link VTref = {mv/1000:.3f} V")
        require(3200 <= mv <= 3900, "目标电压偏离本板 3.6 V，检查电源、共地和 VTref。")
        cpu = t.read32(0xE000ED00)
        print(f"CPUID = 0x{cpu:08X}")
        require((cpu>>24)==0x41 and ((cpu>>4)&0xfff)==0xc60, "未识别到 Cortex-M0+，已停止。")
        require(not t.is_locked(), "芯片受保护，未解锁。")
        require(len(t.read_memory_block8(BASE,8))==8,"无法读取程序区")
        print("已连接 Cortex-M0+。内核识别无法确认具体料号。")
        print("写入会覆盖相应扇区的原程序。请确保电源稳定，并确认这是星轨钟 PY32F030K28T6。")
        if input("输入 FLASH 并回车烧录，其他输入取消 > ").strip()!="FLASH":
            print("已取消，未写入。")
            return
        require(3200 <= s.probe._link.hardware_status.VTarget <= 3900, "目标电压异常，已停止。")
        t.halt()
        FileProgrammer(s,chip_erase='sector',smart_flash=False,keep_unwritten=True,
                       trust_crc=False,no_reset=True).program(BytesIO(data),file_format='bin',base_address=BASE)
        t.halt()
        actual=bytes(t.read_memory_block8(BASE,len(data)))
        require(actual==data, "回读内容不一致，请检查供电和接线。")
        t.reset()
        print("烧录成功，2324 字节回读一致，已请求复位。请断开下载器后重新上电测试。")
if __name__=='__main__':
    try: main()
    except (Exception,KeyboardInterrupt) as exc:
        print("操作未完成。",type(exc).__name__,str(exc))
        print("请检查两节电池、VTref、GND、SWDIO、SWCLK 及 NRST 线序。未请求解锁或整片擦除。")
        sys.exit(1)
