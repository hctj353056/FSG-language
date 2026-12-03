# FSG 旧示例文法拆解与新版转换

> 状态：文法分析与迁移记录，不是可执行性证明。
>
> 范围：`早期符语/符语.py`、旧双层词表、汇编规范及 `examples/` 中 22 个旧示例。
>
> 新版依据：`docs/语法探索样例-01.md` 当前的 `hav`、`def`、`名称.类型`、分支、字符串和集合表达形式。

## 一、先区分三套旧规则

旧示例并不属于同一语言层级：

1. **符语符号命令**：以 `<`、`>`、`+`、`-`、`.`、`,`、`[`、`]` 和 `|` 操作单元、指针、循环及自定义命令。
2. **旧高级自然语言层**：`001.fsg` 使用 `声明`、`引`、`模块`、`定义`、`递归`、`流程`、`输出`、`使用` 等词。
3. **FSG 汇编层**：其余多数示例使用寄存器、标签、段、数据定义、指令和跳转。

当前新版是高级语言设计，不能把汇编寄存器和内存地址机械改名后就视为完成迁移。

## 二、符语符号命令的局部文法

以下文法从实现和测试样例提取，只覆盖已出现的命令：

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

其状态至少包含：稀疏单元列表、当前指针和自定义命令表。新版当前没有指针、单元和跳转循环规则，因此本次不把符语命令伪装成高级语言表达式。

## 三、`001.fsg` 的旧高级层局部文法

```ebnf
Program        = MetadataBlock, ImportStatement, ModuleDefinition, ModuleCall ;
MetadataBlock  = "声明：", {MetadataItem}, "；" ;
MetadataItem   = Identifier, ":", Text, Newline ;
ImportStatement= "引", QuotedText ;
ModuleDefinition
               = "模块", QuotedName, "：", {ModuleItem}, "；" ;
ModuleItem     = Definition | Recursion | FlowDefinition | Statement ;
Definition     = "定义", QuotedText ;
Recursion      = "递归", QuotedText, ["传入", Identifier] ;
FlowDefinition = "流程", QuotedName, "：", {Statement}, "；" ;
Statement      = InputStatement | ComputeStatement | OutputStatement ;
InputStatement = "输入", Expression ;
ComputeStatement
               = Expression, ("得到" | "/"), Expression, ["得到", Identifier] ;
OutputStatement= "输出", Expression ;
ModuleCall     = "使用.", Identifier ;
```

`ComputeStatement` 只是对现有自然语言句式的表面归纳，旧资料没有给出完整表达式优先级和无歧义解析规则。

## 四、汇编示例的实际文法

### 4.1 程序结构

```ebnf
AssemblyProgram = {AssemblyLine} ;
AssemblyLine    = Directive | LabelDefinition | Instruction
                | Comment | EmptyLine ;
LabelDefinition = Identifier, ":" ;
Comment         = ";", {Character} ;
Instruction     = Mnemonic, [Operand, {",", Operand}] ;
Operand         = Register | Number | Label | Address | String ;
Register        = "R0" | "R1" | "R2" | "R3"
                | "R4" | "R5" | "R6" | "R7"
                | "PC" | "SP" | "BP" ;
Address         = Number | Label | "[", (Number | Label | Register), "]" ;
```

### 4.2 示例实际使用的段与数据规则

```ebnf
Directive       = SectionDirective | GlobalDirective | DataDirective ;
SectionDirective= ".SECTION", (".text" | ".rodata" | ".data")
                | ".RODATA" | ".DATA" ;
GlobalDirective = ".GLOBAL", Identifier | ".全局", Identifier ;
DataDirective   = ".STR", String
                | ".DW", Number, {",", Number}
                | "DB", DataItem, {",", DataItem} ;
DataItem        = Number | String ;
```

### 4.3 示例实际使用的指令类别

- 数据与地址：`LOADIMM`、`LOAD`、`STORE`、`MOV`、`PUSH`、`POP`。
- 算术：`ADD`、`SUB`、`MUL`、`DIV`、`MOD`。
- 比较：`CMP`。
- 控制流：`JMP`、`JE`、`JNE`、`JG`、`JGE`、`JL`、`JLE`、`CALL`、`RET`。
- 输出：`PRINT`、`PRINTS`。
- 结束：`HALT`。
- 中文对应形式：`载常`、`打印`、`加`、`赋值`、`比较`、`若大于跳转`、`跳转`、`停止`。

词法规范中还存在未在这批示例出现的指令，不能为了“覆盖规范”而伪造示例用法。

## 五、旧结构到新版的转换映射

| 旧结构 | 当前新版形式 | 边界 |
| --- | --- | --- |
| 常量或数据绑定 | `hav 名称.类型 = 值;` | 仅当旧寄存器或数据标签确实承担值绑定角色 |
| 数据结构或字段 | `hav 名称(字段.类型, ...);` | 仅转换已经明确的数据结构 |
| 计算过程 | `def 名称 = 表达式;` | 右侧表达结果，不保留寄存器过程 |
| `ADD/SUB/MUL/DIV/MOD` | `+`、`-`、`*`、`/`、`%` | 操作数改为有名称的值 |
| `CMP` 与条件跳转 | `~ 条件 => 结果` | 只承接可结构化分支，不保留标签 |
| `CALL` | `名称(参数)` | 参数和结果语义需能从上下文确定 |
| `RET` | 分支或定义的最终表达式 | 新版当前不引入 `return` |
| `.STR` | `hav 名称.str = '文本';` 或长文本 | 转义和插值仍按新版待议规则 |
| `.DW` 数值序列 | `hav 名称 = [ ... ];` | 集合类型后缀尚未冻结 |
| `PRINT`、`PRINTS` | `print 内容;` | 新版输出语义仍属样例层 |
| 计数循环 | 递归或集合表达式候选 | 不引入新版尚未定稿的 `for`、`while` |
| `HALT`、`停止` | 主程序自然结束 | 不额外创造终止关键字 |
| 段、寄存器、地址、标签、栈 | 暂无对应形式 | 保留在旧汇编层，不强行转换 |

## 六、22 个旧文件的处理清单

新版候选文件统一位于 `examples/current/`。这些文件表达迁移后的写法，尚未经过新版编译器验证。

| 旧文件 | 处理结果 | 说明 |
| --- | --- | --- |
| `001.fsg` | `current/001.fsg` | 转成平均值定义候选；本地路径导入和交互输入规则仍缺 |
| `assembler.fsg` | `current/assembler.fsg` | 保留展示输出与加法意图，不保留伪装的汇编器实现 |
| `assembler_v2.fsg` | 保留旧文件 | 硬编码地址、符号表和输出缓冲区无新版对应规则 |
| `bootstrap_test.fsg` | `current/bootstrap_test.fsg` | 转成文本与算术输出示例 |
| `bubblesort.fsg` | 保留旧文件 | 依赖可变数组、索引写回和内存地址，当前规则不足 |
| `compiler_v0.fsg` | 保留旧文件 | 栈、地址、标签和编译器底层过程不能机械高级化 |
| `compiler_v1.fsg` | 保留旧文件 | 同上 |
| `compiler_v2.fsg` | 保留旧文件 | 同上 |
| `factorial.fsg` | `current/factorial.fsg` | 按阶乘注释意图改成递归定义候选 |
| `fib.fsg` | `current/fib.fsg` | 按“前 10 项”意图改成递归与集合候选，不复制旧无限跳转 |
| `fsg编译器2.fsg` | `current/fsg编译器2.fsg` | 保留可观察的文本与数值输出意图 |
| `fsg编译器2_1.fsg` | 合并到 `current/fsg编译器2.fsg` | 旧文件与其完全重复，不再制造第二份新版副本 |
| `fsg编译器2_中文版.fsg` | `current/fsg编译器2_中文版.fsg` | 文本输出与计数序列候选 |
| `gcd.fsg` | `current/gcd.fsg` | 按欧几里得算法意图改成递归定义候选 |
| `hello.fsg` | `current/hello.fsg` | 按输出意图使用文本，而非继续逐个打印 ASCII 码 |
| `test_jmp_only.fsg` | `current/test_jmp_only.fsg` | 删除无效果的跳过代码，保留实际输出顺序 |
| `test_jump.fsg` | `current/test_jump.fsg` | 循环改为范围序列候选，结束值为 99 |
| `test_loop_cn.fsg` | `current/test_loop_cn.fsg` | 与上项同结构，结束值为 42 |
| `test_loop_en.fsg` | 合并到 `current/test_jump.fsg` | 与 `test_jump.fsg` 表达同一算法和输出 |
| `test_prints.fsg` | `current/test_prints.fsg` | 字符串绑定与输出 |
| `test_simple.fsg` | `current/test_simple.fsg` | 数值输出 |
| `演示_中文.fsg` | `current/演示_中文.fsg` | 按文本输出意图转换 |

汇总：17 个旧文件映射为 15 份新版候选；2 个重复或同语义文件合并；5 个底层文件保留旧汇编形式。

## 七、转换结论与验证边界

1. 这是**文法和表达意图迁移**，不是逐指令行为等价证明。
2. `factorial.fsg`、`fib.fsg` 等旧代码本身存在比较或无条件跳转问题，新版按注释描述的算法意图转换。
3. 范围序列示例把逐项输出改成序列输出，输出形状可能不同。
4. 当前新版尚未给出可执行实现，因此 `current/` 中文件均为设计候选，不应被宣传为已通过编译或运行。
5. 旧汇编文件暂时保留，因为旧虚拟机、汇编器和自举脚本仍引用它们；若直接覆盖，会同时破坏旧验证链。
