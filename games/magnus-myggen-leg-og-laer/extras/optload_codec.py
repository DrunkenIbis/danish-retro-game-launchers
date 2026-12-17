"""Bounded OPTLOADER decoding, transcribed from observed segment1:0031.
Analysis only. Input starts AFTER the two-byte relocation-count header.
"""
class Decoder:
    def __init__(self, data):
        self.data=data;self.pos=0;self.word=self.u16();self.left=16
        self.out=bytearray();self.origins=[]
    def u8(self):
        if self.pos>=len(self.data): raise ValueError('truncated stream')
        x=self.data[self.pos];self.pos+=1;return x
    def u16(self): return self.u8() | self.u8()<<8
    def bit(self):
        x=self.word>>15;self.word=(self.word<<1)&65535;self.left-=1
        if self.left==0: self.word=self.u16();self.left=16
        return x
    def bits(self,n):
        v=0
        for _ in range(n): v=v*2+self.bit()
        return v
    def run(self):
        while len(self.out)<=65536:
            if self.bit():
                self.origins.append(self.pos);self.out.append(self.u8());continue
            if not self.bit(): length=2+self.bit()
            elif not self.bit(): length=4+self.bit()
            elif not self.bit(): length=6+self.bit()
            elif not self.bit(): length=8+self.bits(2)
            elif not self.bit(): length=12+self.bits(3)
            else:
                length=self.u8()
                if length==129: continue
                if length>129: return bytes(self.out),self.pos,self.origins
            high=0
            if length!=2:
                if not self.bit():
                    if self.bit(): high=1 if not self.bit() else 2+self.bits(1)
                elif not self.bit(): high=4+self.bits(2) if not self.bit() else 8+self.bits(3)
                elif not self.bit(): high=16+self.bits(4)
                elif not self.bit(): high=32+self.bits(4)
                elif not self.bit(): high=48+self.bits(4)
                else: high=64+self.bits(6)
            distance=(high<<8)+self.u8()+1
            if distance>len(self.out): raise ValueError(('invalid backreference',distance,len(self.out),self.pos))
            for _ in range(length):
                self.origins.append(self.origins[-distance]);self.out.append(self.out[-distance])
        raise ValueError('output exceeds segment limit')
