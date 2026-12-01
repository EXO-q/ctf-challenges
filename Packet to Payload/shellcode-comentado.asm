section .text
    global _start

_start:
    jmp stage0_entry

stage0_entry:
    call show_msg
    db '¡Ahora tengo control de tu computadora! (Es broma, esto es un CTF)', 0x0a

show_msg:
    pop rsi
    mov rdx, 68
    mov rax, 1
    mov rdi, 1
    syscall
    jmp verify_payload

verify_payload:
    xor rax, rax
    xor rbx, rbx
    add al, 0x42
    cmp al, 0x42
    jne .skip
.skip:
    jmp heap_groom

heap_groom:
    sub rsp, 64
    add rsp, 64
    jmp resolve_imports

resolve_imports:
    ; Fragmento 3 (bytes 10-14)
    sub rsp, 32

    mov al, 0xdd
    xor al, 0xa8
    mov byte [rsp+10], al

    mov al, 0xce
    xor al, 0xfa
    mov byte [rsp+11], al

    mov al, 0xa5
    xor al, 0xf7
    mov byte [rsp+12], al

    mov al, 0x43
    xor al, 0x27
    mov byte [rsp+13], al

    mov al, 0x85
    xor al, 0xb1
    mov byte [rsp+14], al

    jmp stage2_dispatch

stage2_dispatch:
    ; Fragmento 1 (bytes 0-4)
    mov al, 0xb6
    xor al, 0xfe
    mov byte [rsp], al

    mov al, 0xfc
    xor al, 0xb0
    mov byte [rsp+1], al

    mov al, 0x9c
    xor al, 0xa8
    mov byte [rsp+2], al

    mov al, 0x85
    xor al, 0xfe
    mov byte [rsp+3], al

    mov al, 0x91
    xor al, 0xc1
    mov byte [rsp+4], al

    jmp pivot_context

pivot_context:
    ; Fragmento 5 (bytes 20-24)
    mov al, 0xc1
    xor al, 0xa4
    mov byte [rsp+20], al

    mov al, 0xa2
    xor al, 0xd6
    mov byte [rsp+21], al

    mov al, 0xc5
    xor al, 0xf5
    mov byte [rsp+22], al

    mov al, 0xdc
    xor al, 0xe9
    mov byte [rsp+23], al

    mov al, 0xee
    xor al, 0x93
    mov byte [rsp+24], al

    jmp finalize_stage

finalize_stage:
    ; Fragmento 2 (bytes 5-9)
    mov al, 0x79
    xor al, 0x3a
    mov byte [rsp+5], al

    mov al, 0x17
    xor al, 0x23
    mov byte [rsp+6], al

    mov al, 0xe9
    xor al, 0x99
    mov byte [rsp+7], al

    mov al, 0x16
    xor al, 0x49
    mov byte [rsp+8], al

    mov al, 0xa3
    xor al, 0xe4
    mov byte [rsp+9], al

    jmp resolve_imports_retry

resolve_imports_retry:
    ; Fragmento 4 (bytes 15-19)
    mov al, 0x8c
    xor al, 0xd3
    mov byte [rsp+15], al

    mov al, 0xa1
    xor al, 0xf2
    mov byte [rsp+16], al

    mov al, 0x60
    xor al, 0x05
    mov byte [rsp+17], al

    mov al, 0xbb
    xor al, 0xf8
    mov byte [rsp+18], al

    mov al, 0x23
    xor al, 0x71
    mov byte [rsp+19], al

    jmp cleanup_trace

cleanup_trace:
    mov rax, 60
    xor rdi, rdi
    syscall