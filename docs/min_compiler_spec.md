# FSG 最小编译器规格

> 目标：用旧版 FSG 汇编实现最小编译器。  
> 范围：`compiler_v0` 及后续自举工作，不代表已经全部完成。

## 1. 输入与输出

输入为 `assembler_spec.md` 所定义的汇编子集；输出为 `bytecode_format.md` 所定义的 FSGB。

最小能力：

1. 解析指令、标签、段和数据定义。
2. 收集并解析前向、后向标签。
3. 生成代码与只读数据。
4. 报告未知指令、操作数错误和标签错误。

## 2. 最小指令子集

- 数据：`LOADIMM`、`MOV`、`PUSH`、`POP`。
- 算术：`ADD`、`SUB`、`MUL`、`DIV`、`MOD`。
- 比较与控制：`CMP`、`JMP`、`JE`、`JNE`、`JG`、`JGE`、`JL`、`JLE`、`CALL`、`RET`。
- 输出与结束：`PRINT`、`PRINTS`、`HALT`、`NOP`。

后续再加入 `LOAD`、`STORE`、位运算和输入。操作码与可执行状态统一引用 `vm_instruction_set.md`。

## 3. 两遍扫描

第一遍：

- 去除注释与空白；
- 记录段状态；
- 计算指令和数据长度；
- 保存标签地址。

第二遍：

- 生成指令操作码和操作数；
- 解析标签；
- 输出代码、只读数据及文件头。

长度计算必须与实际编码一致，例如当前 VM 的 `LOADIMM` 为 6 字节，跳转与调用为 2 字节。

## 4. 最小验证

- 基础数值输出：`examples/legacy/test_simple.fsg`。
- 寄存器算术：`examples/legacy/最小编译器测试.fsg`。
- 字符串输出：`examples/legacy/test_prints.fsg`。
- 条件与跳转：`examples/legacy/test_jump.fsg`。
- 自举脚本：`bootstrap/bootstrap_test_v0.py`、`bootstrap/bootstrap_verify.py`。

测试通过必须记录实际命令和输出，不能只依据源码存在就宣称完成。

## 5. 后续阶段

1. 统一两个编译器与 VM 的操作码、文件头和操作数长度。
2. 增加内存读写与完整表达式。
3. 验证 Stage 1 编译自身及产物一致性。
4. 再考虑优化、调试信息和错误恢复。
