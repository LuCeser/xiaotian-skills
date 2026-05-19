# xiaotian-skills

小天的专属学习技能包，基于 [Hermes Agent](https://github.com/nousresearch/hermes-agent) 的 Skill 框架构建。

## 技能列表

| 技能 | 说明 |
|------|------|
| [math-education](./math-education/) | 数学教育全流程：错题分析、作业批改、练习卷生成 |
| [word-dictation](./word-dictation/) | 英语/语文默写听写：词库管理、FSRS间隔复习、音频缓存、批改评分 |
| [student-data](./student-data/) | 学生学习数据架构：记忆模型、学科档案、记录读写规范 |

## 结构

```
xiaotian-skills/
├── math-education/        # 数学教育
│   ├── SKILL.md
│   └── references/
├── word-dictation/        # 默写听写
│   ├── SKILL.md
│   └── references/
└── student-data/          # 学习数据
    └── SKILL.md
```

每个技能目录遵循 Hermes Skill 规范：`SKILL.md` 定义触发条件与操作流程，`references/` 存放参考资料。
