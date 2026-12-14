#include "engine.h"
#include "synth.h"
#include <cstdio>
using namespace roam;
struct Out {
    Synth a;
    void on(int i,int m,int t){a.on(i,m,t);}
    void off(int i){a.off(i);}
};
int main(){
    Out out;
    out.a.init(44100); Engine<Out> e(out);
    uint16_t f[3]={};
    // Em, C, G, D. Muted strings are skipped on the sweep.
    const int chords[][6]={{0,2,2,0,0,0},{-1,3,2,0,1,0},{3,2,0,0,0,3},{-1,-1,0,2,3,2}};
    for(int t=0;t<10500;t++){
        int b=t%1200;
        uint16_t deck=0;
        for(auto &x:f)x=0;
        if(t==25 || t==4825)deck=64;
        if(t==4830)deck=256;
        if(t<4800){
            for(int s=0;s<6;s++){
                int c=chords[t/1200][s]-1;
                if(c>=0)f[c/2]|=1<<(11-2*s-c%2);
                if(c>=-1 && (b==80+s*23 || b==790-s*15))deck|=1<<(11-2*s);
            }
        }else if(t<9600){
            int k=(t-4800)/300, offset=(t-4800)%300;
            int melody[]={0,3,2,0,3,0,1,3,3,2,0,3,2,0,3,2};
            int s=(k%4==3 || k==14)?4:5;
            int c=melody[k]-1;
            if(c>=0)f[c/2]|=1<<(11-2*s-c%2);
            if(offset==60)deck=1<<(11-2*s);
        }
        if(t==9600) deck=64;
        e.frame(t,f,deck,false);
        for(int i=t*441/10;i<(t+1)*441/10;i++){
            int16_t v=out.a.sample();fwrite(&v,2,1,stdout);
        }
    }
}
