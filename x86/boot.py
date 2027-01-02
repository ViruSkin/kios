"""The start of kios (boot.s of Ki, examples/x86) with what a system needs that another may take the place of while the machine runs:
  python3 x86/boot.py KILANG/examples/x86 OUT      OUT: a folder that gets build.sh, font.s and boot.s, changed as told here
- The image is kept as it was before it ran (pristine): a system that has run cannot be started again from its own bytes.
- A system started in the place of another (restart in over.ki) is on trial for 190 s, until (keep) says that it is good. If it faults or ends
  before, or the time is over, the one before it is started again from memory. When the kernel hangs, another processor sees that the
  time is over and stops it with an NMI.
- A system that is good, and faults or ends with a code all the same, is started again from memory too, by itself and without the firmware (again_own): the world comes back
  as the disk has it. Not if it fell less than a minute ago: then the machine starts anew by the firmware, which begins all devices.
- hw-call 13: the rdx bytes at the real address rsi take the place of the program that runs, the machine going on as it is (kern-go in over.ki); on trial if word 46 is 1.
- A kernel that falls while the system goes on without it (again_mem): the programs on the other processors are stopped, each with its registers kept, what the kernel knows is copied to SAVE, and the
  kernel of this image takes the place of the one that fell, as in hw-call 13; it takes the world from there, looks whether it is sound, and goes on (fell-take in over.ki). So when a kernel put in place by
  hw-call 13 fails on trial. Words of INFO for it, from the kernel: 50 1 when the world is there, 51 1 while a disk is at work (then the disk is asked for the world: again_own), 52 where its arrays begin, 53 their
  bytes, 54 to 59 where m, ctx, pctx, g, nt and hs of kst are, 60 where its 8 numbers are, 61 the form of the world. Not twice within a minute: then again_own.
- hw-call 15: this kernel has failed, as it finds itself (rsi 1: as a fault; 0: the world in memory is not sound: again_own).
- hw-call 14: the kernel is at work (rsi 1); it does something long, and goes on with it (2); it is not watched from now on (0). A watched one that says nothing for a minute is stopped with an NMI by
  a processor with nothing to do, which looks once a second, and again_own follows; if not even that helps (a device that does not answer holds the processor), the machine starts anew by its firmware.
- A fault, and that NMI, tell where the kernel was: rip, then what on its stack looks like the places it was called from.
- hw-call 16: the marks (bit 6) of rdx entries of the tables of the kernel's window, from the one numbered rsi on, go away; nothing else of them changes.
- hw-call 17: the piece of 2 MiB at the entry numbered rsi of those tables gets the free table numbered rdx, by pages of 4 KiB: the same memory with the same rights.
- hw-call 11: from now on hw-time counts from rsi (a world that was paused has its own time); no program may run yet. 12: the word rdx to the port rsi.
- hw-call 10: rsi 0 when the trial ends (0: there is none), 2 it is good, 1 back to the one before.
Words of info from 40 on: 40 where the image is as it was, 41 its bytes, 42 where it runs, 43 to 45 the same of the system before,
46: 1 on trial, 2 the one started in the place of this one failed, 3 the kernel did, and the world went on in memory; 47: where the world is that the system before this one gives (hand-do in over.ki), 0: it does not. (20 to 39 are the kernel's: kword.)
48: how many bytes the system said that failed; the last 2048 of them lie from word 256 on, a ring ((last-failure) in over.ki). 49: the counter of the processor when it fell.
Each place that is changed has to be there exactly once: a new boot.s of Ki that is not as this file knows it ends the build."""
import os, shutil, sys
src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
for f in ("build.sh", "font.s"): shutil.copy(os.path.join(src, f), out)
t = open(os.path.join(src, "boot.s")).read()
def put(old, new, times=1):
    global t
    if t.count(old) != times: sys.exit("x86/boot.py: boot.s has changed: %d times %r" % (t.count(old), old))
    t = t.replace(old, new)

# ---- the image as it was, before a byte of it is written (not one with a model: more than 64 MiB)
put("""        mov r12, [rbx+96]       # boot services
""", """        mov r12, [rbx+96]       # boot services
        mov ecx, offset image_size
        cmp rcx, 0x4000000
        ja 1f
        xor ecx, ecx
        mov edx, 2
        mov r8d, offset image_size
        shr r8d, 12
        lea r9, [rsp+0x60]
        call [r12+40]           # AllocatePages
        test rax, rax
        jnz 1f
        mov rdi, [rsp+0x60]
        lea rsi, first[rip]
        mov ecx, offset image_size
        cld
        rep movsb
        mov rax, [rsp+0x60]
        mov i_pris[rip], rax
        mov qword ptr i_prisn[rip], offset image_size
1:
""")
put("""i_low:  .quad 0                 # 144: 3 pages below 1 MiB for the start of the other processors
        .quad 0
""", """i_low:  .quad 0                 # 144: 3 pages below 1 MiB for the start of the other processors
        .quad 0
        .fill 20, 8, 0          # the kernel's
i_pris: .quad 0
i_prisn: .quad 0
i_at:   .quad 0
i_old:  .quad 0, 0, 0
i_state: .quad 0
        .quad 0
i_said: .quad 0
i_fell: .quad 0
        .fill 462, 8, 0         # to the end of the page
""")
put("        mov ecx, 20\n        rep movsq\n", "        mov ecx, 512\n        rep movsq\n", 2)
put("""        pop qword ptr i_packn[rip]
""", """        pop qword ptr i_packn[rip]
        lea rdi, info[rip+160]
        xor eax, eax
        mov ecx, 20
        rep stosq
        cmp qword ptr i_state[rip], 1
        jne 1f
        dec rax
        mov trial[rip], rax     # from now on; for how long is said when there is a clock
1:
""")
put("""        lea rax, pack[rip]
        shl rax, 25
""", """        lea rax, first[rip]
        shl rax, 25
        shr rax, 25
        mov i_at[rip], rax
        cmp qword ptr trial[rip], 0
        je 1f
        call now
        add rax, 1900000000
        mov trial[rip], rax
1:
        lea rax, pack[rip]
        shl rax, 25
""")
put("""dver:   .quad 0
""", """dver:   .quad 0
trial:  .quad 0                 # when the trial ends (now), 0: none
toff:   .quad 0                 # what is added to the time of the counter: a world that was paused goes on with its own time (hw-call 11)
nmis:   .long 0, 0
beat:   .quad 0                 # the counter of the processor when the kernel last was at work, 0: it is not watched
late:   .quad 0                 # ... when it was first seen to say nothing
took:   .quad 0                 # ... when again_mem last was
ktrial: .long 0                 # 1: what is on trial is a kernel (hw-call 13)
traced: .long 0
dying:  .long 0                 # 1: on the way to a start from memory
ready:  .long 0                 # 1: what the machine is, is told (INFO)
saidn:  .quad 0                 # how many bytes were said, and the last of them
said:   .fill 2048, 1, 0
""")

# ---- lock: the other processors run this code while the tables change, and look into them whenever they like. So the large page with the code never
# loses the right to run; when the code has pages of its own, the rest of that page loses it
put("""        # nothing runs ...
        lea rdi, pdpt1[rip+32]
""", """        # nothing runs (but, for now, the large page with this code: entries r10 to r11) ...
        call codeat
        lea r10, pdlow[rip]
        cmp cl, 21
        je 1f
        lea r10, pdpt1[rip]
1:      lea r11, [rsi-1]
        shr rdi, cl
        shr r11, cl
        lea r11, [r10+r11*8]
        lea r10, [r10+rdi*8]
        lea rdi, pdpt1[rip+32]
""")
put("""        call prot
        jc 8f
        mov rdi, block[rip]
""", """        call prot
        jc 8f
        or r9, -1               # ... nor does the rest of the large page
        call codeat
        lea rsi, first[rip]
        shl rsi, 25
        shr rsi, 25
        call prot
        jc 8f
        call codeat
        lea rdi, lock_end[rip]
        shl rdi, 25
        shr rdi, 25
        call prot
        jc 8f
        movabs r9, 0x7ffffffffffffffd
        mov rdi, block[rip]
""")
put("""noexec: bts qword ptr [rdi], 63 # ecx entries at rdi
        add rdi, 8
""", """wtab:   pop rax                 # the tables are changed through others (pmlx): rdi where the kernel's window begins; rdi, r8, r9, r10 are kept (wend)
        push rdi
        push r8
        push r9
        push r10
        mov r9, rax
        mov r8, cr3
        lea rax, pmlx[rip]
        shl rax, 25
        shr rax, 25
        mov cr3, rax
        mov rdi, pml4[rip+16]
        and rdi, -0x1000
        movabs rax, PHYS
        add rdi, rax
        jmp r9
codeat: lea rdi, first[rip]     # the large pages with this code: from rdi to rsi, of 2^cl bytes each
        shl rdi, 25
        shr rdi, 25
        lea rsi, tables[rip]
        shl rsi, 25
        shr rsi, 25
        mov ecx, 30
        mov rax, rsi
        shr rax, 32
        jnz 1f
        mov ecx, 21
1:      dec rsi
        shr rdi, cl
        shr rsi, cl
        inc rsi
        shl rdi, cl
        shl rsi, cl
        ret
noexec: cmp rdi, r10            # ecx entries at rdi, but those from r10 to r11
        jb 1f
        cmp rdi, r11
        jbe 2f
1:      bts qword ptr [rdi], 63
2:      add rdi, 8
""")

# ---- a fault, or the end of the program
put("""        call puts
        jmp reset

# ---- the serial ports""", """        call puts
        jmp died

# ---- the serial ports""")
put("""reset:  mov ecx, 0x4000 """, """        cmp qword ptr trial[rip], 0     # it ended
        jne died
        test rbx, rbx
        jz reset
died:   mov eax, 1
        xchg dying[rip], eax
        test eax, eax
        jnz reset               # a fault on this way
        cmp qword ptr trial[rip], 0
        je 5f
        cmp dword ptr ktrial[rip], 0    # another system, not another kernel
        je back_old
5:      cmp dword ptr ready[rip], 0
        je 6f
        mov ecx, 0x1b
        rdmsr
        test eax, 0x100
        jz 6f
        movabs r13, PHYS + INFO
        add r13, block[rip]
        cmp qword ptr [r13+50*8], 1
        jne 6f
        cmp qword ptr [r13+51*8], 0
        jne 6f
        mov rcx, took[rip]
        test rcx, rcx
        jz again_mem
        rdtsc
        shl rdx, 32
        or rax, rdx
        sub rax, rcx
        imul rdx, i_hz[rip], 60
        cmp rax, rdx
        jae again_mem
6:      cmp qword ptr trial[rip], 0
        jne back_old
fall_own:
        cmp dword ptr ready[rip], 0
        je reset
        cmp qword ptr i_pris[rip], 0
        je reset
        mov ecx, 0x1b           # only the first processor: the others are stopped below, and it would begin with the firmware
        rdmsr
        test eax, 0x100
        jz reset
        cmp qword ptr i_state[rip], 2
        jne 1f
        rdtsc
        shl rdx, 32
        or rax, rdx
        sub rax, i_fell[rip]
        imul rdx, i_hz[rip], 60
        cmp rax, rdx
        jb reset
1:      mov r14d, 1
        lea rdi, msg_own[rip]
        jmp 3f
back_old:                       # the system before this one, from memory
        xor r14d, r14d
        lea rdi, msg_back[rip]
3:      cli
        cld
        mov qword ptr trial[rip], 0
        call puts
        # no device writes to memory any more (but bridges and the screen)
        mov ebx, 0x80000000
1:      mov eax, ebx
        call pci_at
        in eax, dx
        cmp ax, 0xffff
        je 2f
        lea eax, [rbx+8]
        call pci_at
        in eax, dx
        shr eax, 24
        cmp eax, 3
        je 2f
        cmp eax, 6
        je 2f
        lea eax, [rbx+4]
        call pci_at
        in ax, dx
        and eax, 0xfffb
        out dx, ax
2:      add ebx, 0x100
        cmp ebx, 0x81000000
        jb 1b
        lea rax, pmlx[rip]
        shl rax, 25
        shr rax, 25
        mov cr3, rax
        movabs r8, PHYS
        mov ebx, INFO
        lea rsi, said[rip]
        mov edi, INFO + 2048
        mov ecx, 256
        rep movsq
        mov rax, saidn[rip]
        mov [rbx+48*8], rax
        rdtsc
        shl rdx, 32
        or rax, rdx
        mov [rbx+49*8], rax
        test r14d, r14d
        jnz again_own
        mov r11, [rbx+43*8]
        mov r10, [rbx+44*8]
        mov r9, [rbx+45*8]
        mov [rbx+40*8], r11
        mov [rbx+41*8], r10
        xor eax, eax
        mov [rbx+43*8], rax
        mov [rbx+44*8], rax
        mov [rbx+45*8], rax
        mov qword ptr [rbx+46*8], 2
        mov [rbx+47*8], rax
        lea rsi, [r11+r8]
        lea rdi, [r9+r8]
        mov rcx, r10
        rep movsb
        mov rsi, r9
        mov rdx, r10
        mov ecx, [r8+r9+0x40]
        add rcx, r9
        add rcx, r8
        jmp rcx
again_mem:                      # the kernel alone, the machine and the world in memory going on
        cli
        cld
        mov qword ptr trial[rip], 0
        mov dword ptr ktrial[rip], 0
        mov qword ptr beat[rip], 0
        mov qword ptr late[rip], 0
        mov dword ptr nmis[rip], 0
        lea rdi, msg_mem[rip]
        call puts
        mov eax, ss             # if this is the NMI: the next one may come
        mov rcx, rsp
        push rax
        push rcx
        pushfq
        mov eax, cs
        push rax
        lea rax, 1f[rip]
        push rax
        iretq
1:      mov edi, 1              # the programs on the other processors stop, as at the end of their slice
1:      cmp rdi, npcs[rip]
        jae 3f
        mov rdx, rdi
        pcof rdx
        cmp qword ptr [rdx+HERE], 1
        jne 2f
        cmp qword ptr [rdx+STATE], 1
        jne 2f
        mov qword ptr [rdx+STOP], 1
        call ipi
2:      inc edi
        jmp 1b
3:      mov esi, 100000         # some 0.1 s: one that stands in a device is not waited for
4:      mov edi, 1
1:      cmp rdi, npcs[rip]
        jae 3f
        mov rdx, rdi
        pcof rdx
        cmp qword ptr [rdx+HERE], 1
        jne 2f
        cmp qword ptr [rdx+STATE], 1
        je 5f
2:      inc edi
        jmp 1b
5:      in al, 0x80
        dec esi
        jnz 4b
3:      lea rax, pmlx[rip]
        shl rax, 25
        shr rax, 25
        mov cr3, rax
        mov ebx, INFO
        lea rsi, said[rip]
        mov edi, INFO + 2048
        mov ecx, 256
        rep movsq
        mov rax, saidn[rip]
        mov [rbx+48*8], rax
        rdtsc
        shl rdx, 32
        or rax, rdx
        mov [rbx+49*8], rax
        mov took[rip], rax
        mov qword ptr [rbx+46*8], 3
        mov qword ptr [rbx+47*8], 1
        mov edi, SAVE           # the words 50 to 65, the 8 numbers; from the next page on the arrays
        lea rsi, [rbx+50*8]
        mov ecx, 16
        rep movsq
        mov rsi, [rbx+60*8]
        mov ecx, 8
        rep movsq
        mov edi, SAVE + 4096
        mov rsi, [rbx+52*8]
        mov rcx, [rbx+53*8]
        rep movsb
        mov qword ptr [rbx+50*8], 0
        movabs rbx, PHYS
        mov rdi, block[rip]
        lea rdi, [rdi+rbx+VLO]
        mov r8, rdi
        mov ecx, (INFO - VLO) >> 3
        xor eax, eax
        rep stosq
        mov rdi, r8
        lea rsi, payload[rip]
        mov ecx, offset payload_size
        rep movsb
        lea rax, pml4[rip]
        shl rax, 25
        shr rax, 25
        mov cr3, rax
        mov qword ptr pcs[rip+0x2000+INUSER], 0
        mov dword ptr traced[rip], 0
        mov dword ptr dying[rip], 0
        mov esp, VHI - 64
        mov qword ptr [rsp], 1
        lea rax, name[rip]
        mov [rsp+8], rax
        mov qword ptr [rsp+16], 0
        mov qword ptr [rsp+24], 0
        mov eax, VLO
        mov rax, [rax+24]
        jmp rax
again_own:                      # this system, from its bytes as they were, to where it runs: the other processors, the tables and the code that copies must not be there
        mov ecx, 0x830
        xor edx, edx
        mov eax, 0xc4500        # INIT to all but this one: they wait to be started
        mfence
        wrmsr
        mov ecx, 20000
1:      in al, 0x80
        dec ecx
        jnz 1b
        mov r11, i_pris[rip]
        mov r10, i_prisn[rip]
        mov r9, i_at[rip]
        mov [rbx+40*8], r11
        mov [rbx+41*8], r10
        xor eax, eax
        mov [rbx+43*8], rax
        mov [rbx+44*8], rax
        mov [rbx+45*8], rax
        mov qword ptr [rbx+46*8], 2
        mov [rbx+47*8], rax
        # in the memory of the program, which is over: a root, the physical memory (1), 0 to 2 GiB (2, 3, 4) as the program had them, the code (5)
        mov r12, block[rip]
        add r12, VLO
        lea rdi, [r12+r8]
        mov ecx, 5 * 512
        rep stosq
        lea rdi, [r12+r8]
        lea rax, [r12+0x2003]
        mov [rdi], rax
        lea rax, [r12+0x1003]
        mov [rdi+8], rax
        lea rax, [r12+0x3003]
        mov [rdi+0x2000], rax
        lea rax, [r12+0x4003]
        mov [rdi+0x2008], rax
        mov eax, 0x83
        xor ecx, ecx
1:      mov [rdi+rcx*8+0x1000], rax
        add rax, 0x40000000
        inc ecx
        cmp ecx, 512
        jb 1b
        mov rax, block[rip]
        or rax, 0x83
        mov ecx, VLO >> 21
1:      mov rdx, rcx
        shl rdx, 21
        add rdx, rax
        mov [rdi+rcx*8+0x3000], rdx
        inc ecx
        cmp ecx, VHI >> 21
        jb 1b
        lea rsi, hop[rip]
        lea rdi, [r12+r8+0x5000]
        mov rax, rdi
        mov ecx, offset hop_size
        rep movsb
        lea rsi, [r11+r8]
        lea rdi, [r9+r8]
        mov rcx, r10
        mov esp, VHI - 64
        jmp rax
hop:    mov cr3, r12
        rep movsb
        mov rsi, r9
        mov rdx, r10
        mov ecx, [r8+r9+0x40]
        add rcx, r9
        add rcx, r8
        jmp rcx
        .set hop_size, . - hop
pci_at: mov edx, 0xcf8
        out dx, eax
        mov edx, 0xcfc
        ret
reset:  mov ecx, 0x4000 """)
put("""msg_nl:    .asciz "\\n"
""", """msg_nl:    .asciz "\\n"
msg_back:  .asciz "\\nkios: this system failed: back to the one before it\\n"
msg_hang:  .asciz "\\nkios: the kernel did not answer, and was stopped where it was"
msg_from:  .asciz "\\nki: on its stack "
msg_mem:   .asciz "\\nkios: the kernel failed: another one takes its place, the world stays in memory\\n"
msg_own:   .asciz "\\nkios: this system failed: it is started again from memory\\n"
""")

put("""        je 3f
        sti
        hlt
        jmp 2b
3:      cli
        mov qword ptr [rbx+SLEEPS], 0
""", """        je 3f
        call now                # in a second it looks at the kernel again
        add rax, 10000000
        call arm
        mov qword ptr [rbx+ARMED], 1
        sti
        hlt
        cli
        jmp idle
3:      cli
        mov qword ptr [rbx+SLEEPS], 0
""")
put("""1:      lea rdi, msg_fault[rip]
        call puts
""", """1:      cmp dword ptr [rsp], 2
        jne 1f
        lea rdi, msg_hang[rip]
        call puts
1:      lea rdi, msg_fault[rip]
        call puts
""")
put("""        mov rax, cr2
        call hex
        lea rdi, msg_nl[rip]
        call puts
        jmp died
""", """        mov rax, cr2
        call hex
        mov eax, 1              # where it was called from: once, a second fault may come of this
        xchg traced[rip], eax
        test eax, eax
        jnz 3f
        mov rsi, [rsp+24]       # the stack it had
        and rsi, -8
        cmp rsi, VLO
        jb 3f
        lea rdi, msg_from[rip]
        call puts
        mov ebx, 16
        mov edx, offset payload_size
        add rdx, VLO
1:      cmp rsi, VHI - 8
        jae 3f
        mov rax, [rsi]
        add rsi, 8
        cmp rax, VLO
        jb 1b
        cmp rax, rdx
        jae 1b
        call hex
        dec ebx
        jnz 1b
3:      lea rdi, msg_nl[rip]
        call puts
        jmp died
""")
put("""        # its stack as Linux leaves it: argc 1, argv, no environment
""", """        mov dword ptr ready[rip], 1
        # its stack as Linux leaves it: argc 1, argv, no environment
""")

put("""        .set FAR, """, """        .set SAVE, 0x43000000   # what a kernel knew that fell (again_mem): above all that Ki gives a program, below the stack
        .set FAR, """)
# hw-start with a hart that cannot be (bit 63): where the array lies
put("""hw_start:                       # rdi: the hart, rsi: the array, rdx: from which element
""", """hw_start:                       # rdi: the hart, rsi: the array, rdx: from which element
        mov rax, rsi
        test rdi, rdi
        js back
""")

# ---- what a system says is kept in its image, which is seen from every table: a fault may come under any
put("""putc:   call putscr
""", """putc:   push rcx
        push rdi
        lea rdi, said[rip]
        mov rcx, saidn[rip]
        inc qword ptr saidn[rip]
        and ecx, 2047
        mov [rdi+rcx], al
        pop rdi
        pop rcx
        call putscr
""")

# ---- a processor with nothing to do looks at the time: while there is a trial, the first that sees it over stops the kernel; else the first that sees it say nothing for a minute, and still a second later
put("""        cmp rax, rcx
        jb 1b
2:      cli
        mov qword ptr [rbx+SLEEPS], 1
""", """        cmp rax, rcx
        jb 1b
        mov rdx, trial[rip]
        test rdx, rdx
        jz 4f
        cmp rax, rdx
        jb idle
        jmp 5f
4:      mov rcx, beat[rip]
        test rcx, rcx
        jz 2f
        rdtsc
        shl rdx, 32
        or rax, rdx
        mov rsi, rax
        sub rax, rcx
        jb 2f
        imul rdx, i_hz[rip], 60
        cmp rax, rdx
        jb 2f
        mov rcx, late[rip]
        test rcx, rcx
        jnz 6f
        mov late[rip], rsi
        jmp 2f
6:      sub rsi, rcx
        jb 2f
        cmp rsi, i_hz[rip]
        jb 2f
        imul rdx, i_hz[rip], 15
        cmp rsi, rdx
        jae reset               # the NMI did not help
5:      mov eax, 1
        xchg nmis[rip], eax
        test eax, eax
        jnz idle
        mov edx, pcs[rip+0x2000+APIC]
        mov eax, 0x400          # NMI
        mov ecx, 0x830
        mfence
        wrmsr
        jmp idle
2:      cli
        mov qword ptr [rbx+SLEEPS], 1
""")
put("""        jz 19f
        mov rax, -38
        jmp 9f
""", """        jz 19f
        dec ecx
        jz 20f
        dec ecx
        jz 21f
        dec ecx
        jz 22f
        dec ecx
        jz 23f
        dec ecx
        jz 24f
        dec ecx
        jz 25f
        dec ecx
        jz 26f
        dec ecx
        jz 27f
        mov rax, -38
        jmp 9f
26:     lea rax, [rsi+rdx]      # 16: the marks of rdx entries of the window's tables from the one numbered rsi on go away (window-split in over.ki)
        cmp rsi, 511*512
        ja 1f
        cmp rdx, 511*512
        ja 1f
        cmp rax, 511*512
        ja 1f
        call wtab
        mov r9, rdx
        lea rdi, [rdi+rsi*8+0x1800000]
        test r9, r9
        jz 3f
2:      mov rax, [rdi]
        test al, 1
        jz 5f
        test al, 0x80
        jz 4f
        btr qword ptr [rdi], 6
        jmp 5f
4:      btr qword ptr [rdi], 5  # a table of pages of 4 KiB, looked into since the last time
        jnc 5f
        and rax, -0x1000
        movabs r10, PHYS
        add r10, rax
        mov ecx, 512
6:      btr qword ptr [r10], 6
        add r10, 8
        dec ecx
        jnz 6b
5:      add rdi, 8
        dec r9
        jnz 2b
3:      xor eax, eax
        jmp wend
27:     cmp rsi, 32             # 17: the piece of 2 MiB of the entry numbered rsi gets the table numbered rdx, if that is free
        jb 1f
        cmp rsi, 511*512
        jae 1f
        cmp rdx, 5120
        jae 1f
        call wtab
        mov r9, rdx
        shl r9, 12
        lea r9, [rdi+r9+0x400000]
        lea rdi, [rdi+rsi*8+0x1800000]
        mov r10, [rdi]
        mov eax, r10d
        and eax, 0x81
        cmp eax, 0x81
        jne 7f
        cmp qword ptr [r9], 0
        jne 7f
        btr r10, 7              # as the piece was, but for its mark
        btr r10, 6
        mov ecx, 512
        mov rax, r9
6:      mov [rax], r10
        add r10, 0x1000
        add rax, 8
        dec ecx
        jnz 6b
        movabs rax, PHYS
        sub r9, rax
        or r9, 0x23
        mov [rdi], r9
        xor eax, eax
        jmp wend
7:      mov rax, -22
wend:   mov cr3, r8
        pop r10
        pop r9
        pop r8
        pop rdi
        jmp 9f
1:      mov rax, -22
        jmp 9f
25:     cmp rsi, 1
        je died
        mov dword ptr dying[rip], 1
        jmp fall_own
24:     cmp rsi, 2
        jne 1f
        cmp qword ptr beat[rip], 0
        je 9f
1:      xor eax, eax
        test rsi, rsi
        jz 1f
        rdtsc
        shl rdx, 32
        or rax, rdx
1:      mov beat[rip], rax
        mov qword ptr late[rip], 0
        mov dword ptr nmis[rip], 0
        jmp 9f
23:     cli                     # the rdx bytes at the real address rsi are the program from now on; the machine goes on as it is
        cld
        mov ebx, INFO
        cmp qword ptr [rbx+46*8], 1
        jne 1f
        mov dword ptr nmis[rip], 0
        call now
        add rax, 1900000000
        mov dword ptr ktrial[rip], 1
        mov trial[rip], rax     # on trial, as a system is, before a byte is changed: what fails here too leads back
1:      mov r12, cr3
        lea rax, pmlx[rip]
        shl rax, 25
        shr rax, 25
        mov cr3, rax
        movabs rbx, PHYS
        mov rdi, block[rip]     # its memory, but for what it knows of the machine (INFO): zero, then its bytes
        lea rdi, [rdi+rbx+VLO]
        mov r8, rdi
        mov ecx, (INFO - VLO) >> 3
        xor eax, eax
        rep stosq
        mov rdi, r8
        add rsi, rbx
        mov rcx, rdx
        rep movsb
        mov cr3, r12
        mov esp, VHI - 64
        mov qword ptr [rsp], 1
        lea rax, name[rip]
        mov [rsp+8], rax
        mov qword ptr [rsp+16], 0
        mov qword ptr [rsp+24], 0
        mov eax, VLO
        mov rax, [rax+24]
        jmp rax
22:     mov eax, edx            # the word rdx to the port rsi
        mov edx, esi
        out dx, ax
        jmp 9f
21:     call now                # it is the time rsi now
        sub rsi, rax
        add toff[rip], rsi
        cmp qword ptr trial[rip], 0
        je 1f
        add trial[rip], rsi     # the trial takes as long as before
1:
        mov qword ptr pcs[rip+0x2000+ARMED], 0
        jmp 9f
20:     mov rax, trial[rip]
        test rax, rax
        jz 9f
        cmp rsi, 1
        je back_old
        cmp rsi, 2
        jne 9f
        mov qword ptr trial[rip], 0
        jmp 9f
""")
# ---- the floating point registers of a slot lie in its record (element 35 says where, seen through PHYS): there are as many slots as the memory holds
put("""        mov rdi, [rcx+35*8]
        and edi, 511
        mov rsi, rdi
        shl rsi, 10
        lea rax, fpa[rip]
        add rsi, rax
        inc edi
""", """        mov rsi, [rcx+35*8]
        mov rdi, rsi
""")
put("""        mov rsi, [rcx+35*8]
        and esi, 511
        shl rsi, 10
        lea rax, fpa[rip]
        add rsi, rax
""", """        mov rsi, [rcx+35*8]
""")
put("fpa:    .fill 512 * 1024, 1, 0\n", "")
# (hw_start put the number of the slot there: the kernel has said where before it asks)
put("""        mov rax, rdx
        xor edx, edx
        mov esi, 68
        div rsi
        mov [rcx+35*8], rax
""", "")
# programs have the addresses up to 127 TiB: entries 2 to 253 of the root are theirs, not 2 to 33
put("        mov ecx, 32\n        cld\n", "        mov ecx, 252\n        cld\n")
# ---- the time that hw-call 11 gave
put("""        mul qword ptr tmul[rip]
        mov rax, rdx
        pop rdx
        ret
""", """        mul qword ptr tmul[rip]
        mov rax, rdx
        add rax, toff[rip]
        pop rdx
        ret
""")
put("""        inc rax
        jz 1f
        dec rax
        mul qword ptr i_hz[rip]
""", """        inc rax
        jz 1f
        dec rax
        sub rax, toff[rip]      # toff may be less than 0: the time of a world that was handed over is a little behind
        jns 3f
        xor eax, eax
3:      mul qword ptr i_hz[rip]
""")
# ---- clock_nanosleep too (lib/linux.ki of Ki sleeps by it)
put(" 0x650023,", " 0x650023, 0x7300e6,")
# ---- the screen moves up by half when it is full (a shadow of its bytes is kept in memory; only the cells that change are drawn), so that who types at it sees the end
i, j = t.index("# the screen, if there is one: cells of 8 x 16;"), t.index("cell:   mov r8, i_fbl[rip]")
if t.count("shadow") or not 0 < j - i < 4000: sys.exit("x86/boot.py: the screen of boot.s has changed")
t = t[:i] + """# the screen, if there is one: cells of 8 x 16, 512 a line and 135 lines at most
putscr: cmp qword ptr scr[rip], 0
        je 9f
        push rax
        push rcx
        push rdx
        push rsi
        push rdi
        push r8
        push r9
        push r10
        push r11
        movzx r8d, al
        cmp r8d, 10
        je 5f
        cmp r8d, 8
        je 7f
        cmp r8d, 32
        jb 8f
        cmp r8d, 127
        jae 8f
        mov eax, scry[rip]
        shl eax, 9
        add eax, scrx[rip]
        lea rdi, shadow[rip]
        mov [rdi+rax], r8b
        call glyph
        mov eax, scrx[rip]
        inc eax
        mov scrx[rip], eax
        cmp eax, 512
        jae 5f
        shl eax, 3
        add eax, 8
        cmp rax, i_fbw[rip]
        jbe 8f
5:      mov dword ptr scrx[rip], 0
        mov eax, scry[rip]
        inc eax
        cmp eax, 135
        jae 1f
        mov ecx, eax
        inc ecx
        shl ecx, 4
        cmp rcx, i_fbh[rip]
        ja 1f
        mov scry[rip], eax
        jmp 8f
1:      mov r10d, eax           # full: r10 lines, all go up by half of them, r11
        mov r11d, eax
        shr r11d, 1
        mov dword ptr scry[rip], 0
2:      mov dword ptr scrx[rip], 0
3:      mov eax, scry[rip]
        mov ecx, eax
        shl eax, 9
        add eax, scrx[rip]
        add ecx, r11d
        cmp ecx, r10d
        mov r8d, 0
        jae 4f
        shl ecx, 9
        add ecx, scrx[rip]
        lea rdi, shadow[rip]
        mov r8b, [rdi+rcx]
4:      lea rdi, shadow[rip]
        cmp r8b, [rdi+rax]
        je 6f
        mov [rdi+rax], r8b
        call glyph
6:      inc dword ptr scrx[rip]
        cmp dword ptr scrx[rip], 512
        jb 3b
        inc dword ptr scry[rip]
        cmp scry[rip], r10d
        jb 2b
        mov dword ptr scrx[rip], 0
        sub r10d, r11d
        mov scry[rip], r10d
        jmp 8f
7:      cmp dword ptr scrx[rip], 0
        je 8f
        dec dword ptr scrx[rip]
8:      pop r11
        pop r10
        pop r9
        pop r8
        pop rdi
        pop rsi
        pop rdx
        pop rcx
        pop rax
9:      ret
glyph:  cmp r8d, 32             # the byte r8 (0: none) in the cell at hand; rax, rcx, rdx, rsi, rdi, r8 and r9 are used
        jae 1f
        mov r8d, 32
1:      sub r8d, 32
        imul r8d, r8d, 11
        lea rsi, font[rip]
        add rsi, r8
        call cell
        mov ecx, 11
2:      mov dl, [rsi]
        mov r9d, 8
        push rdi
3:      shr dl, 1
        sbb eax, eax
        and eax, 0xc8c8c8
        mov [rdi], eax
        add rdi, 4
        dec r9d
        jnz 3b
        pop rdi
        add rdi, r8
        inc rsi
        dec ecx
        jnz 2b
        ret
""" + t[j:]
put("scry:   .long 0\n", "scry:   .long 0\nshadow: .zero 69120\n")
open(os.path.join(out, "boot.s"), "w").write(t)
