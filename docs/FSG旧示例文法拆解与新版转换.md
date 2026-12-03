# FSG 旧示例文法拆解与新版转换

> 性质：迁移记录，不是可执行性证明。  
> 范围：符语、`001.fsg` 和原 `examples/` 的 22 个旧文件。

## 1. 三套旧规则

- **符语**：指针、单元、符号命令和自定义命令。
- **旧高级自然语言层**：`001.fsg` 的模块、流程和自然语言计算句式。
- **旧汇编层**：其余多数示例的寄存器、标签、段和指令。

新版只承接能映射到当前高级语法的设计意图，不把底层操作机械改名。

## 2. 符语局部文法

```ebnf
SymbolProgram = {Command} ;
Command       = MoveLeft | MoveRight | Increase | Decrease
              | Output | Input | LoopOpen | LoopClose
              | DefineCommand | CallCommand ;
MoveLeft      = "<", Digits ;
MoveRight     = ">", Digits ;
Increase      = "+", Digits ;
Decrease      = "-", Digits ;
Output        = "." ;
Input         = "," ;
LoopOpen      = "[" ;
LoopClose     = "]" ;
DefineCommand = "|", Name, "=", CommandString ;
CallCommand   = "|", Name, ";" ;
```

当前新版没有指针、单元和跳转循环规则，因此不转换这套状态机。

## 3. `001.fsg` 局部文法

```ebnf
Program         = MetadataBlock, ImportStatement, ModuleDefinition, ModuleCall ;
MetadataBlock   = "声明：", {MetadataItem}, "；" ;
MetadataItem    = Identifier, ":", Text, Newline ;
ImportStatement = "引", QuotedText ;
ModuleDefinition
                = "模块", QuotedName, "：", {ModuleItem}, "；" ;
ModuleItem      = Definition | Recursion | FlowDefinition | Statement ;
Definition      = "定义", QuotedText ;
Recursion       = "递归", QuotedText, ["传入", Identifier] ;
FlowDefinition  = "流程", QuotedName, "：", {Statement}, "；" ;
OutputStatement = "输出", Expression ;
ModuleCall      = "使用.", Identifier ;
```

旧资料没有完整的表达式优先级和无歧义解析规则，不能进一步推成正式文法。

## 4. 汇编文法入口

旧汇编结构统一见 `assembler_spec.md`；指令见 `vm_instruction_set.md`。本文不再复制整套指令表。

## 5. 转换映射

| 旧结构 | 当前形式 | 边界 |
| --- | --- | --- |
| 值或数据绑定 | `hav 名称.类型 = 值;` | 先确认其实际角色 |
| 计算过程 | `def 名称 = 表达式;` | 不保留寄存器过程 |
| 算术指令 | `+`、`-`、`*`、`/`、`%` | 操作数改为命名值 |
| 比较与条件跳转 | `~ 条件 => 结果` | 只转换可结构化分支 |
| 调用 | `名称(参数)` | 参数和结果需明确 |
| 返回 | 最终表达式 | 不引入 `return` |
| 字符串数据 | `hav 名称.str = ...;` | 转义仍待定义 |
| 数值序列 | `hav 名称 = [ ... ];` | 集合类型后缀未冻结 |
| 输出 | `print 内容;` | 样例语义 |
| 计数循环 | 递归或集合候选 | 不新增 `for`、`while` |
| 段、寄存器、地址、标签、栈 | 保留旧版 | 当前无对应规则 |

## 6. 原 22 个文件的处理

| 旧文件（现位于 `legacy/`） | 处理 |
| --- | --- |
| `001.fsg` | `current/001.fsg`；输入和列表属性仍是候选 |
| `assembler.fsg` | `current/assembler.fsg`；只迁移输出与算术意图 |
| `assembler_v2.fsg` | 保留旧版；依赖地址与缓冲区 |
| `bootstrap_test.fsg` | `current/bootstrap_test.fsg` |
| `bubblesort.fsg` | 保留旧版；依赖可变数组和地址写回 |
| `compiler_v0.fsg` | 保留旧版 |
| `compiler_v1.fsg` | 保留旧版 |
| `compiler_v2.fsg` | 保留旧版 |
| `factorial.fsg` | `current/factorial.fsg`；按阶乘意图改写 |
| `fib.fsg` | `current/fib.fsg`；不复制旧无限跳转 |
| `fsg编译器2.fsg` | `current/fsg编译器2.fsg` |
| `fsg编译器2_1.fsg` | 与上项合并，不生成重复新版 |
| `fsg编译器2_中文版.fsg` | `current/fsg编译器2_中文版.fsg` |
| `gcd.fsg` | `current/gcd.fsg`；按欧几里得算法意图改写 |
| `hello.fsg` | `current/hello.fsg` |
| `test_jmp_only.fsg` | `current/test_jmp_only.fsg`；保留实际输出顺序 |
| `test_jump.fsg` | `current/test_jump.fsg`；范围序列候选 |
| `test_loop_cn.fsg` | `current/test_loop_cn.fsg` |
| `test_loop_en.fsg` | 合并到 `current/test_jump.fsg` |
| `test_prints.fsg` | `current/test_prints.fsg` |
| `test_simple.fsg` | `current/test_simple.fsg` |
| `演示_中文.fsg` | `current/演示_中文.fsg` |

汇总：17 个旧文件形成 15 份迁移候选，2 个重复或同语义文件合并，5 个底层文件只保留旧版。

## 7. 验证边界

- 转换依据算法意图，不是逐指令行为等价。
- 范围序列可能改变输出形状。
- 新版候选尚未通过编译器验证。
- 旧版继续供旧工具链使用，位于 `examples/legacy/`。
- 后续新增的语法样板不计入上述 15 份迁移候选。
