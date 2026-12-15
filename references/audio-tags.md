# Eleven v4 Turbo 音频标签

[官方音频标签指南](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4)和[提示词最佳实践](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices)介绍了方括号提示的用法。下面是常用表达和可试的节奏提示。效果随音色与上下文变化，模型可能忽略或读出不合适的标签。

| 意图 | 可用提示 | 标注示例 |
| --- | --- | --- |
| 温暖、关心 | `[warm]`、`[gently]` | `[warm]今天辛苦了，坐下歇一会儿吧。` |
| 兴奋、惊讶 | `[excited]`、`[surprised]` | `[surprised]这封信是写给我的？` |
| 好奇、调皮 | `[curious]`、`[mischievously]` | `[curious]你把它藏在哪儿了？` |
| 悲伤、哽咽 | `[sad]`、`[crying]` | `[sad]那是我最后一次见到他。` |
| 耳语、喊话 | `[whispers]`、`[shouts]` | `[whispers]嘘，别把猫吵醒了。` |
| 放慢、加快 | `[slowly]`、`[rushed]` | `[slowly]吸气，放松肩膀。` |
| 短暂停顿 | `[short pause]`、`[long pause]` | `我有个消息。[short pause]我们入选了！` |
| 轻笑、大笑 | `[chuckles]`、`[laughs]` | `[chuckles]你还真记得啊。` |
| 叹气、清嗓 | `[sighs]`、`[clears throat]` | `[sighs]好吧，明天再试一次。` |

## 标注原则

- 先选适合角色的基础音色，再用标签表达短暂变化。把语气提示放在受影响的语句前，笑声和叹气等反应放在要发声的位置。
- 保留台词、换行和已有标签。避免在「哈哈」旁重复添加笑声，也不要把动作描写随意改成声音。
- 优先利用原有标点和分段。节奏提示只表达相对快慢，不能指定精确倍速或停顿毫秒数。v4 Turbo 不接受数值语速控制，见 [OpenRouter 接入说明](https://openrouter.ai/blog/announcements/elevenlabs-on-openrouter/)。
- 标签会计入文本长度和用量。不要在每个短句前堆叠标签。原文直读时不新增标签，也不要假定方括号内的原文一定会被照字读出。

## 连续对白示例

同一人从迟疑转为欣喜，只标出转折。

```text
你说，最后一个名额……
[surprised]留给我了？
[laughs]那我得赶紧收拾行李了！
```
