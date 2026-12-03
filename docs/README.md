# FSG 文档索引

## 当前高级语言

- `语法探索样例-01.md`：当前候选语法与局部 EBNF；样板在 `examples/current/`。
- `FSG语言词汇参照表.md`：跨语言词汇、当前选择与待决词法。
- `FSG类型体系参考资料.md`：类型分类、构造与关系，非正式规范。

## 旧版实现

- `assembler_spec.md`：旧汇编行结构、段、标签和操作数。
- `vm_instruction_set.md`：以 `src/simple_vm.py` 为基准的操作码、长度和执行状态。
- `bytecode_format.md`：当前 VM 的 32 字节文件头与代码／只读数据布局。
- `min_compiler_spec.md`：最小编译器能力、两遍扫描和验证要求。
- `FSG中文关键字.md`：旧汇编中文助记符。
- `FSG语言双层词表规范.md`：旧高级层与汇编层映射。

## 迁移与历史

- `FSG旧示例文法拆解与新版转换.md`：旧规则拆解、转换边界和原 22 文件清单。
- `MEMORY.md`：历史自举摘要及日期、完成度口径提醒。

## 示例入口

- `examples/legacy/`：旧版示例及旧规范样板。
- `examples/current/`：当前语法迁移候选及当前规范样板。

## 维护约定

1. 指令语义只在 `vm_instruction_set.md` 展开。
2. 文件布局只在 `bytecode_format.md` 展开。
3. 汇编书写规则只在 `assembler_spec.md` 展开。
4. 当前语法只在 `语法探索样例-01.md` 展开。
5. 成套代码放 `examples/`，文档保留规则、边界和链接。
6. 设计候选、历史实现和已验证结果必须明确区分。
