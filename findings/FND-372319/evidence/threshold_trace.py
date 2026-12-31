# Own model of bip-wayscript.md signature-opcode steps 3-5 (text model only, no pinned code executed)
# Defined types (0x01,0x02,0x40 and combos of those bits): non-empty sig succeeds only if it verifies (modelled as sig == "valid:<pk>")
# Unknown types (any other t incl 0x04, 0x00, 0x05): step 4 - verification skipped, treated successful if sig non-empty; step 5 CHECKSIGADD pushes count+1
DEFINED={0x01,0x02,0x03,0x40,0x41,0x42,0x43}
def checksigadd(count, t, sig, pk):
    if sig == b"": return count  # step 5 empty = failed check, count unchanged
    if t in DEFINED:
        return count+1 if sig == ("valid:"+pk).encode() else None  # None = script fail on verify failure (step 3)
    else:
        return count+1  # step 4 unknown: skipped, successful
def threshold_2_of_3(sigs):
    # script order: pk01, pk02, pk04 each CHECKSIGADD, then OP_2 OP_EQUAL / NUMEQUALVERIFY style threshold 2
    count=0
    for (t,pk),sig in zip([(0x01,"pk1"),(0x02,"pk2"),(0x04,"pk4")], sigs):
        r=checksigadd(count,t,sig,pk)
        if r is None: return False
        count=r
    return count>=2
cases={
 "honest 2 real sigs (pk1+pk2, empty for pk4)": [b"valid:pk1", b"valid:pk2", b""],
 "signer1 alone + fabricated 1-byte for pk4": [b"valid:pk1", b"", b"\x01"],
 "signer2 alone + fabricated 1-byte for pk4": [b"", b"valid:pk2", b"\x01"],
 "no real sig, fabricated only for pk4": [b"", b"", b"\x01"],
 "signer1 alone, empty for pk4": [b"valid:pk1", b"", b""],
 "anyone: fabricated for pk4 + fabricated for pk1 (invalid)": [b"junk", b"", b"\x01"],
}
for name,sigs in cases.items():
    print(f"{name}: threshold_reached={threshold_2_of_3(sigs)}")
