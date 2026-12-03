# FSG 旧版中文助记符

> 范围：旧汇编及 `fsg编译器1.py` 的中文输入形式。  
> 当前高级语言词汇见 `FSG语言词汇参照表.md`。

## 1. 常用对照

| 中文 | 英文 | 功能 |
| --- | --- | --- |
| 加载 | LOAD | 内存加载 |
| 存储 | STORE | 内存写入 |
| 载常 | LOADIMM | 加载立即数 |
| 入栈 | PUSH | 压栈 |
| 出栈 | POP | 弹栈 |
| 赋值 | MOV | 寄存器移动 |
| 加 | ADD | 加法 |
| 减 | SUB | 减法 |
| 乘 | MUL | 乘法 |
| 除 | DIV | 除法 |
| 取反 | NEG | 取反 |
| 取余 | MOD | 取模 |
| 比较 | CMP | 比较 |
| 与 | AND | 按位与 |
| 或 | OR | 按位或 |
| 异或 | XOR | 按位异或 |
| 非 | NOT | 按位取反 |
| 左移 | SHL | 左移 |
| 右移 | SHR | 右移 |
| 跳转 | JMP | 无条件跳转 |
| 若等跳转 | JE | 相等跳转 |
| 若不等跳转 | JNE | 不等跳转 |
| 若大于跳转 | JG | 大于跳转 |
| 若不小于跳转 | JGE | 大于等于跳转 |
| 若小于跳转 | JL | 小于跳转 |
| 若不大于跳转 | JLE | 小于等于跳转 |
| 调用 | CALL | 调用 |
| 返回 | RET | 返回 |
| 打印 | PRINT | 输出整数 |
| 输入 | INPUT | 输入整数 |
| 打印串 | PRINTS | 输出字符串 |
| 停止 | HALT | 停止 |
| 空操作 | NOP | 空操作 |
| 系统调用 | SYSCALL | 原生调用 |
| 调试 | DEBUG | 调试 |

## 2. 示例与兼容

中文示例见：

- `examples/legacy/test_jmp_only.fsg`
- `examples/legacy/test_loop_cn.fsg`
- `examples/legacy/fsg编译器2_中文版.fsg`

`simple_vm.py` 的 VM 操作码以 `vm_instruction_set.md` 为准。`fsg编译器1.py` 的部分中文映射采用不同 I/O 和停止操作码，不能把中文源码直接视为跨实现兼容。
