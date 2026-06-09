# Action Sprite Atlas

`action-sprite-atlas` 是一个 Codex 技能，用于把一张角色参考图生成单个动作精灵图集。它适合为 LingoPet 或其他桌宠/小游戏工作流制作小尺寸动作帧，例如专注模式、音乐律动、功德木鱼，或自定义的挥手、跳跃、攻击等动作。

默认规格为 `192x208` 像素单格，按指定行列输出一张完整 atlas。技能只负责生成单个动作图集，不会打包完整桌宠，也不会生成 `pet.json`。

## 仓库内容

```text
.
├── SKILL.md
├── scripts/
│   ├── prepare_action_sprite_run.py
│   └── finalize_action_sprite_run.py
└── evals/
    └── evals.json
```

## 输入要求

使用技能时通常需要提供：

- `reference`：角色参考图的绝对路径
- `action`：动作描述，例如“挥手”“跳跃落地”“挥剑”
- `frames`：帧数，必须为正整数
- `rows` / `cols`：图集行列，可选；默认 `1 x frames`

可选参数：

- `name`：角色或输出名称
- `cell_width` / `cell_height`：单格尺寸，默认 `192 x 208`
- `mode`：内置模式，可选 `focus`、`rhythm`、`merit`
- `style_notes`：额外风格约束
- `output_dir`：运行目录

## 内置模式

- `focus`：专注/工作模式，默认 4 帧，角色使用笔记本电脑，并包含轻微动作或眨眼。
- `rhythm`：音乐律动模式，默认 8 帧，通常为 `2 x 4`，动作需要能连续循环。
- `merit`：功德木鱼模式，默认 4 帧，角色坐姿敲木鱼，要求敲击帧清晰接触木鱼。

## 使用流程

先准备一次生成运行：

```bash
python scripts/prepare_action_sprite_run.py \
  --reference /absolute/path/to/reference.png \
  --action "waving with the left hand" \
  --frames 4 \
  --rows 1 \
  --cols 4 \
  --name "my-pet" \
  --output-dir /absolute/path/to/run \
  --force
```

脚本会生成：

```text
run/
├── action_request.json
├── prompts/
│   └── atlas-prompt.md
├── references/
│   ├── character-reference.png
│   └── layout-guide.png
└── final/
```

然后用 `prompts/atlas-prompt.md`、角色参考图和 `layout-guide.png` 调用 Codex 的图像生成能力，得到一张完整 atlas。

生成结果确认无误后，保存并校验：

```bash
python scripts/finalize_action_sprite_run.py \
  --run-dir /absolute/path/to/run \
  --source /absolute/path/to/generated-output.png
```

如果生成图视觉正确但导出尺寸略有偏差，可以在人工确认后添加：

```bash
--allow-resize
```

校验成功后会输出：

```text
run/final/atlas.png
run/final/validation.json
```

## 视觉约束

- 输出必须是一张完整 atlas，而不是多张独立图片。
- 每个格子只放一个角色动作帧，帧数必须准确。
- 默认透明背景；只有明确要求绿幕时才使用纯色抠图背景。
- 不要出现文字、编号、边框、网格线、阴影、场景、速度线、拖影或发光特效。
- 不要裁切角色、跨格、重复相同帧或发生明显身份漂移。
- 风格应保持小型游戏精灵感：轮廓清晰、配色克制、动作读得出来。

## 安装建议

如果要作为本地 Codex 技能使用，可以将本仓库内容放入：

```text
%USERPROFILE%\.codex\skills\action-sprite-atlas
```

确保目录中包含 `SKILL.md`、`scripts/` 和 `evals/`。

## 许可

请根据目标项目需要补充许可证文件。
