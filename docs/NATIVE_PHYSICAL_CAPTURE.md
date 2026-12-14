# Sprint 5 — physical read-only capture evidence

Reference installation: Brötje BSW NEO 12, DI 3.1.5, transparent Waveshare RS232/TCP gateway. Windows, htheatpump 1.3.2, capture utility commit 15d3b35, offline acceptance commit e012669 (6/6 passed). Tester reported physical customer-menu adjustment and restoration on 14 December 2026. No remote parameter setters were sent.

| Session (CET) | Physical setting | SP69 readback | SP69 checksum | SP69 exchange (ms) |
| --- | --- | --- | --- | --- |
| 20:19:18 | 20.0 | 20.0 | A1 | 36.230 |
| 20:21:57 | 20.5 | 20.5 | AE | 36.073 |
| 20:24:01 | 20.0 | 20.0 | A1 | 35.817 |

All three sessions completed LIN, SP9, SP69, SP9, LOUT with normal response header 02 fd e0 d0 00 00 and checksum validation. LIN/LOUT returned OK. All six SP9 responses matched byte-for-byte:
```
SP,NR=9,ID=9,NAME=3.1.5,LEN=4,TP=0,BIT=0,VAL=8481,MAX=0,MIN=0,WR=0,US=1
```
SP69 returned:
```
SP,NR=69,ID=69,NAME=HKR Soll_Raum,LEN=4,TP=1,BIT=1,VAL=20.0,MAX=25.0,MIN=10.0,WR=1,US=1
```
The second capture changed VAL to 20.5; the third matched the first byte-for-byte. The operator confirmed that the physical menu permits 0.5 °C steps, not the previously assumed 0.1 °C. See NATIVE_WRITE_VALIDATION.md for corrected policy and manual references.

This demonstrates changed values across separate sessions under the observed conditions. It does not establish a unique controller identity, authentication, resistance to arbitrary replay, buffering behavior following faults or the semantics of SP9 VAL=8481. No claim is made that the native setter accepts any particular increment. Physical writes and live reconciliation remain disabled. No private gateway address is retained here. Raw capture files remain with the tester.

The proposed first physical test is restricted to SP69, 20.0 to 20.5 and separately authorized restoration, subject to outstanding hardware and authorization gates. This is not an approval or a live test instruction.
