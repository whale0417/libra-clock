#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 821
#define N (W*W)
#define M (2*N)
typedef unsigned long long U;
typedef struct {int key,v;} Node;
static Node heap[M*3];
static U block[M],vias[N],used[M],vused[N],own;
static int n,seq,cost[M],stamp[M],prev[M],dir[M],tree[M],age[M],goal,tgt,tid;
static int cnt[60],pins[60][100],plen[60],paths[60][100000],order[60],total,tries;
int dx[]={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
int dist(int p,int q){
 int x=abs(p%W-q%W),y=abs(p%N/W-q%N/W);
 return 10*(x>y?x:y)+4*(x<y?x:y)+(p/N!=q/N?130:0);
}
void push(int p,int val,int from,int d){
 cost[p]=val;stamp[p]=seq;prev[p]=from;dir[p]=d;
 int k=++n,key=val+dist(p,goal)*11/10;
 while(k>1&&heap[k/2].key>key){heap[k]=heap[k/2];k/=2;}
 heap[k]=(Node){key,p};
}
int pop(){
 int v=heap[1].v,k=1,c;Node end=heap[n--];
 while((c=2*k)<=n){if(c<n&&heap[c+1].key<heap[c].key)c++;
 if(heap[c].key>=end.key)break;heap[k]=heap[c];k=c;}
 heap[k]=end;return v;
}
int path(int p,int g,int net,int penalty){
 seq++;goal=g;n=0;push(p,0,-1,-1);
 while(n){
 int b=pop();if(stamp[b]<0)continue;stamp[b]=-seq;
 if(tree[b]==tid)return b;
 for(int d=0;d<9;d++){
 int v=d==8?(b<N?b+N:b-N):b+dx[d];if(stamp[v]==-seq||(block[v]&own))continue;
 int t=cost[b]+(d==8?230:d>=4?14:10)+(dir[b]!=d?14:0)+age[v];
 if(d==8){if(vias[v%N])continue;if(vused[v%N]&~own)t+=penalty*6;}
 if(used[v]&~own)t+=penalty;
 if(stamp[v]!=seq||cost[v]>t)push(v,t,b,d);
 }}
 return -1;
}
void mark(int net,int add){
 U bit=1ULL<<net;
 for(int j=0;j<plen[net];j++){
 int p=paths[net][j];if(p<0)continue;
 int via=j>0&&abs(p-paths[net][j-1])==N;
 int s=via?7:5;
 for(int a=-s;a<=s;a++)for(int b=-s;b<=s;b++){
 int r=a*a+b*b,q=p+a+b*W;
 if(r<= (via?21:7)){
 if(add)used[q]|=bit;else used[q]&=~bit;
 if(via){int z=q<N?q+N:q-N;if(add)used[z]|=bit;else used[z]&=~bit;}
 }
 if(r<=(via?41:21)){if(add)vused[q%N]|=bit;else vused[q%N]&=~bit;}
 }}
}
int route(int net,int penalty){
 own=1ULL<<net;tid++;int t[100]={1},l=0;
 int *pp=paths[net],*pin=pins[net];
 pp[l++]=pin[0];tree[pin[0]]=tid;
 for(int i=1;i<cnt[net];i++){
 int best=10000000,p=0,g=0;
 for(int j=1;j<cnt[net];j++)if(!t[j])for(int k=0;k<l;k++)if(pp[k]>=0){
 int d=dist(pin[j],pp[k]);if(d<best){best=d;g=pp[k];p=j;}}
 t[p]=1;
 int cur=path(pin[p],g,net,penalty);
 if(cur<0){printf("FAIL %d pin %d\n",net,p);return 0;}
 pp[l++]=-1;while(cur>=0){tree[cur]=tid;pp[l++]=cur;cur=prev[cur];}
 }
 plen[net]=l;mark(net,1);return 1;
}
int main(){
 FILE*f=fopen("check/grid.bin","rb");if(!f)return 2;
 fread(block,8,M,f);fread(vias,8,N,f);fclose(f);
 f=fopen("check/nets.dat","r");fscanf(f,"%d",&total);
 for(int i=0;i<total;i++){order[i]=i;fscanf(f,"%d",&cnt[i]);for(int j=0;j<cnt[i];j++)fscanf(f,"%d",&pins[i][j]);}fclose(f);
 U redo=~0ULL;
 for(int iter=0;iter<90;iter++){
 for(int i=0;i<total;i++){
 int k=order[i];if(!(redo&(1ULL<<k)))continue;mark(k,0);if(!route(k,30+iter*22))return 1;}
 redo=0;int errors=0;
 for(int k=0;k<total;k++){
 for(int j=0;j<plen[k];j++){
 int p=paths[k][j];if(p<0)continue;U b=used[p];
 if(j&&abs(p-paths[k][j-1])==N)b|=vused[p%N];
 if(b&~(1ULL<<k)){age[p]+=60;redo|=b;errors++;}
 }}
 printf("iter %d conflicts %d, nets %llx\n",iter,errors,redo);fflush(stdout);
 if(!errors)break;
 for(int k=total-1;k>0;k--){int j=rand()%(k+1);int tmp=order[j];order[j]=order[k];order[k]=tmp;}
 }
 f=fopen("check/routes.dat","w");
 for(int i=0;i<total;i++){for(int j=0;j<plen[i];j++)fprintf(f,"%d ",paths[i][j]);fprintf(f,"\n");}fclose(f);
 return redo!=0;
}

