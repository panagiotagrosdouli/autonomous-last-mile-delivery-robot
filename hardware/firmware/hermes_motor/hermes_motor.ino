// Bench reference for a 3.3V-compatible Arduino-style board; validate pin mapping.
#include <Arduino.h>
#include <math.h>
const int PWM[2]={5,6}, DIR[2]={7,8}, ENC_A[2]={2,3}, ENC_B[2]={9,10};
const int ESTOP=4, ENABLE=11; // active-high driver enable, external pull-down required
const float TICKS_PER_REV=1024.0f, MAX_RATE=3.0f, KP=20.0f, KI=8.0f;
volatile long ticks[2]={0,0};
long previous[2]={0,0}; float target[2]={0,0}, integral[2]={0,0};
bool armed=false; unsigned long lastCommand=0,lastLoop=0;
char line[80]; size_t used=0; bool overflow=false;
void enc0(){ticks[0]+=digitalRead(ENC_B[0])?1:-1;}
void enc1(){ticks[1]+=digitalRead(ENC_B[1])?1:-1;}
void stopAll(){armed=false; digitalWrite(ENABLE,LOW); for(int i=0;i<2;i++){analogWrite(PWM[i],0);target[i]=0;integral[i]=0;}}
void command(char* text){
  if(strcmp(text,"STOP")==0){stopAll();return;}
  if(strcmp(text,"ARM")==0){if(digitalRead(ESTOP)==LOW){armed=true;lastCommand=millis();digitalWrite(ENABLE,HIGH);}return;}
  char *end; if(text[0]!='V'||text[1]!=' ')return;
  float l=strtof(text+2,&end); if(end==text+2 || *end!=' ')return;
  char *start=end+1; float r=strtof(start,&end);
  if(end==start || *end!='\0' || !isfinite(l)||!isfinite(r)||fabs(l)>MAX_RATE||fabs(r)>MAX_RATE){stopAll();return;}
  if(armed){target[0]=l;target[1]=r;lastCommand=millis();}
}
void setup(){
  pinMode(ENABLE,OUTPUT);digitalWrite(ENABLE,LOW);pinMode(ESTOP,INPUT_PULLUP);
  for(int i=0;i<2;i++){pinMode(PWM[i],OUTPUT);pinMode(DIR[i],OUTPUT);pinMode(ENC_A[i],INPUT_PULLUP);pinMode(ENC_B[i],INPUT_PULLUP);}
  stopAll();attachInterrupt(digitalPinToInterrupt(ENC_A[0]),enc0,RISING);attachInterrupt(digitalPinToInterrupt(ENC_A[1]),enc1,RISING);
  Serial.begin(115200);lastLoop=millis();
}
void loop(){
  if(digitalRead(ESTOP)==HIGH||(armed&&millis()-lastCommand>250))stopAll();
  for(int k=0;k<32&&Serial.available();k++){char c=Serial.read();if(c=='\n'){if(!overflow){line[used]=0;command(line);}else stopAll();used=0;overflow=false;}else if(c!='\r'){if(used<sizeof(line)-1)line[used++]=c;else overflow=true;}}
  unsigned long now=millis();if(now-lastLoop<20)return;
  float dt=(now-lastLoop)*.001f;lastLoop=now;
  long sample[2];noInterrupts();sample[0]=ticks[0];sample[1]=ticks[1];interrupts();
  for(int i=0;i<2;i++){
    float rate=(sample[i]-previous[i])*6.2831853f/TICKS_PER_REV/dt;previous[i]=sample[i];
    if(!armed||fabs(target[i])<.001f){analogWrite(PWM[i],0);integral[i]=0;continue;}
    float error=target[i]-rate;integral[i]=constrain(integral[i]+error*dt,-10.0f,10.0f);
    float output=constrain(KP*error+KI*integral[i],-255.0f,255.0f);
    digitalWrite(DIR[i],output>=0?HIGH:LOW);analogWrite(PWM[i],(int)fabs(output));
  }
  static unsigned long report=0;if(now-report>=100&&Serial.availableForWrite()>40){report=now;Serial.print("E ");Serial.print(sample[0]);Serial.print(" ");Serial.println(sample[1]);}
}
