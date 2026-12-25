"""Hash-sealed Director4 LearnReturn image-transition compatibility edit.
Provenance: LEARNRETURN-TRANSITION-TEST.md. No asset/palette replacement.
Standalone runtime implementation; no native-reference imports or paths.
"""
import hashlib
import struct
from pathlib import Path
ORIGINAL='f105696d890ed31d2c841906fa6d5314d815c637672dbe7ceeb2d6b7433b31d5'
PREPARED='c3d4c7c7e13d2900c7668b6946bc8882fb36ad21f0ce3770e3b4ab6b27290a38'
OUTPUT_SHA256='8a65711e38fbc455cbe55f08c3baca1dc40623215eae3ace60dff568e7bdf420'
ORIGINAL_EDITED='61341237c4af51acbf926068fa3253c7b27f32fdddd1168b474314c7b80d4142'
PAIRS={ORIGINAL:ORIGINAL_EDITED,PREPARED:OUTPUT_SHA256}

def sha(data): return hashlib.sha256(data).hexdigest()
def require(ok,message):
    if not ok: raise ValueError(message)

def locate(data,expected_value):
    tag,size,off=struct.unpack_from('<4sII',data,0xa788b+3833*20)
    require((tag,size,off)==(b'rcsL',352,1202263),'Lscr map mismatch')
    require(data[off:off+4]==tag,'Lscr tag mismatch')
    d=data[off+8:off+8+size]
    count,table=struct.unpack_from('>HI',d,72)
    require((count,table)==(2,190),'handler table mismatch')
    name,vector,length,start=struct.unpack_from('>HHII',d,table+42)
    require((name,vector,length,start)==(64,10,66,114),'exitFrame descriptor mismatch')
    # Recorded parser resolves name503=puppetPalette and419=puppetTransition.
    # No name table is edited; whole-file hash seals its binding.
    require(d[92:109]==bytes.fromhex('420097030342005745440042019701f701'),'enterFrame mismatch')
    pos=start+34
    require(d[pos:pos+7]==bytes([0x41,expected_value,0x42,1,0x97,1,0xa3]),'transition argument/call mismatch')
    normalized=bytearray(data[off:off+8+size]);normalized[8+pos+1]=9
    require(sha(normalized)=='b8a7d73dc04292f8ee9e6753fcf277567a58966e169435e6c2804bb19ffc2254','resource metadata mismatch')
    return off+8+pos+1

def transform(data,disable=True):
    digest=sha(data)
    require(digest in PAIRS or digest in PAIRS.values(),'Unsupported input SHA256')
    already=digest in PAIRS.values()
    offset=locate(data,0 if already else 9)
    if already or not disable:return data
    result=bytearray(data);result[offset]=0;result=bytes(result)
    require(sha(result)==PAIRS[digest],'output SHA256 mismatch')
    require(result[:offset]==data[:offset] and result[offset+1:]==data[offset+1:],'unrelated byte change')
    locate(result,0)
    return result

if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('destination',type=Path);a=p.parse_args()
    raw=a.source.read_bytes();out=transform(raw)
    with a.destination.open('xb') as f:f.write(out)
    print(json.dumps({'source_sha256':sha(raw),'candidate_sha256':sha(out),'runtime_verified':False}))
