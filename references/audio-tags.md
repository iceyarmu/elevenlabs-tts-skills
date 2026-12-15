# Eleven v4 Turbo 音频标签与表演提示

按台词需要检索下列 16 类、132 个不同提示。先查[表演指南](performance-guide.md)确定转折，再选最接近的一项。可直接查中文感受、使用场景或英文词。每类示例只演示落点，不代表需要使用整组标签。

提示会计入合成输入长度。实际效果取决于音色和上下文，模型可能忽略或读出提示。用最少的提示表达必要的变化，避免假设一条标签会持续到某个固定位置。

- **官** 表示 [ElevenLabs 自动增强与提示词示例](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices#enhancing-input)或[官方 Audio Tags 列表](https://elevenlabs.io/zh/blog/elevenlabs-audio-tags-list)中出现的写法。
- **社** 表示取自[社区参考库](https://github.com/shaharsha/claude-skills/blob/main/skills/elevenlabs-tts/references/audio-tags.md)的用法。社区经验不保证适用于每个声音。
- **拟** 表示本指南按情境选写的自然语言提示，也包括用户提供的例句。标记说明选词依据，不代表独家来源或逐条实测。方括号里的内容可按说话者和语境调整。

**按需查阅**

[基础情绪](#基础情绪) · [细腻情绪](#细腻情绪) · [复杂情绪](#复杂情绪) · [潜台词与掩饰](#潜台词与掩饰)

[语气和态度](#语气和态度) · [音量和发声](#音量和发声) · [音质与气息](#音质与气息) · [语速和节奏](#语速和节奏)

[停顿与迟疑](#停顿与迟疑) · [笑声与笑意](#笑声与笑意) · [呼吸与反应](#呼吸与反应) · [哭泣与失控](#哭泣与失控)

[动态情绪变化](#动态情绪变化) · [长篇旁白](#长篇旁白) · [角色与口音](#角色与口音) · [环境音效](#环境音效)

## 基础情绪

先判断整段最稳定的情绪。短句有明确语境时，一个词就够。惊讶不一定要大声。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[happy]` | 开心，语调上扬 | 官 |
| `[sad]` | 低落 | 官 |
| `[excited]` | 兴奋 | 官 |
| `[angry]` | 生气 | 官 |
| `[annoyed]` | 有些恼火 | 官 |
| `[warm]` | 亲切温暖 | 社 |
| `[surprised]` | 意外 | 官 |
| `[curious]` | 好奇 | 官 |
| `[proud]` | 自豪 | 官 |
| `[tired]` | 疲惫 | 官 |

例句　`[surprised]你连那张车票都留着？`

## 细腻情绪

用于有情绪但不愿外露的时刻。用声音的轻重区分程度，避免把小失落演成绝望。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[quietly disappointed]` | 安静的失落 | 拟 |
| `[cautiously hopeful]` | 不敢太乐观的期待 | 拟 |
| `[a little embarrassed]` | 轻微窘迫 | 拟 |
| `[with a trace of envy]` | 略带羡慕 | 拟 |
| `[faintly amused]` | 淡淡笑意 | 拟 |
| `[quietly impressed]` | 由衷赞许，控制音量 | 拟 |
| `[gently wistful]` | 温柔的怅惘 | 拟 |
| `[pleasantly taken aback]` | 有些惊喜，措手不及 | 拟 |

例句　`[cautiously hopeful]那，我明天还能再来吗？`

## 复杂情绪

让听众听见一种感受和一种克制。若是前后两种相反情绪，就分开放在转折两侧。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[hurt, trying to stay composed]` | 受伤却努力稳住 | 拟 |
| `[relieved, still a little shaken]` | 放心了，余悸还在 | 拟 |
| `[fond but exasperated]` | 又疼爱又无奈 | 拟 |
| `[amused despite the disappointment]` | 失望中觉得好笑 | 拟 |
| `[apologetic but firm]` | 抱歉但坚持 | 拟 |
| `[proud, close to tears]` | 骄傲得快哽咽 | 拟 |
| `[curious with a hint of dread]` | 想知道又害怕答案 | 拟 |
| `[tender, with a flicker of regret]` | 温柔中掠过遗憾 | 拟 |

例句　`[hurt, trying to stay composed]原来你们都知道。`

## 潜台词与掩饰

在人物关系或上下文支持时使用。没有反讽线索时，按字面意思读。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[pretending not to care]` | 装作不在意 | 拟 |
| `[trying to sound annoyed, hiding her relief]` | 用埋怨掩饰放心 | 拟 |
| `[sounding casual to hide the worry]` | 故作轻松，藏住担心 | 拟 |
| `[too cheerful, covering the awkwardness]` | 刻意热情以掩饰尴尬 | 拟 |
| `[hiding the hurt behind a joke]` | 用玩笑掩饰受伤 | 拟 |
| `[asking lightly, afraid of the answer]` | 试探着问，害怕答案 | 拟 |
| `[politely holding back an objection]` | 礼貌地忍住反驳 | 拟 |
| `[keeping a secret, almost giving it away]` | 守着秘密，差点说漏嘴 | 拟 |

例句　`[pretending not to care]谁说我在等你了？`

## 语气和态度

先确定这句话要对听者起什么作用。安慰要留出回应的空间，玩笑要看双方的熟悉程度。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[dryly]` | 一本正经地调侃 | 拟 |
| `[teasing]` | 亲近地打趣 | 拟 |
| `[mischievously]` | 淘气地捉弄人 | 官 |
| `[gently]` | 温和地劝说 | 拟 |
| `[reassuring]` | 让人安心 | 官 |
| `[sympathetic]` | 表达体谅 | 官 |
| `[sarcastic]` | 讽刺 | 官 |
| `[deadpan]` | 面无表情般平直的冷幽默 | 官 |
| `[dismissive]` | 不以为意 | 社 |
| `[firm, without raising the voice]` | 坚定，音量平稳 | 拟 |

例句　`[dryly]真准时，我们刚好散会。`

## 音量和发声

根据距离、对象和环境选。轻声仍要有清晰音节，只有保密或明确要求时才用耳语。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[softly]` | 轻声 | 官 |
| `[quietly]` | 压低音量 | 官 |
| `[whispers]` | 耳语 | 官 |
| `[shouts]` | 喊出 | 官 |
| `[hushed]` | 屏声压低 | 官 |
| `[clear voice across the room]` | 隔一段距离清楚地招呼 | 拟 |
| `[close, low speaking voice]` | 近距离低声说 | 拟 |
| `[bright, projected voice]` | 明亮且传得远 | 拟 |

例句　`[softly]灯给你留着呢。`

## 音质与气息

修饰当前一句的发声。常态音质靠选音色解决。气声过多会影响清晰度。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[breathy voice]` | 带气声 | 拟 |
| `[slightly trembling voice]` | 声音微颤 | 拟 |
| `[dry, tired voice]` | 疲惫发干 | 拟 |
| `[clear, relaxed voice]` | 清楚松弛 | 拟 |
| `[thin, unsteady voice]` | 单薄不稳 | 拟 |
| `[quietly, forcing a steady voice]` | 轻声强装镇定 | 拟 |
| `[rounded, resonant voice]` | 圆润有共鸣 | 拟 |
| `[catching breath between words]` | 字间气息略断 | 拟 |

例句　`[slightly trembling voice]我能再听一遍吗？`

## 语速和节奏

找信息密度或情绪发生变化的位置。数字、姓名和操作步骤要读完整，别让整段一直赶。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[slowly]` | 放慢 | 官 |
| `[rushed]` | 匆忙 | 官 |
| `[drawn out]` | 拖长 | 官 |
| `[snappy]` | 短促利落 | 官 |
| `[even, unhurried pace]` | 从容匀速 | 拟 |
| `[quick with crisp endings]` | 轻快且收尾清楚 | 拟 |
| `[stretching the last word]` | 拖长末词 | 拟 |
| `[a little faster with each phrase]` | 一句比一句稍快 | 拟 |

例句　`[rushed]等一下，门还没关！`

## 停顿与迟疑

用在需要听者消化信息或人物临时改口处。原文已有长停顿时先听其节奏，别叠加省略号和长停顿。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[short pause]` | 短暂停顿 | 官 |
| `[long pause]` | 较长留白 | 官 |
| `[hesitantly]` | 迟疑地开口 | 拟 |
| `[a beat before answering]` | 回答前略停 | 拟 |
| `[pausing to choose the words]` | 斟酌措辞 | 拟 |
| `[faltering mid-sentence]` | 说到一半卡住 | 拟 |
| `[trailing off]` | 句尾逐渐弱下去 | 拟 |
| `[resuming with confidence]` | 停顿后笃定地接上 | 拟 |

例句　`钥匙在……[hesitantly]你那儿吧？`

## 笑声与笑意

带笑的声音能延续到后文，笑出声会占用时间。原文自带「哈哈」时优先只提示笑意。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[smiling voice]` | 含笑说话 | 拟 |
| `[holding back laughter]` | 忍着笑 | 拟 |
| `[chuckles]` | 轻笑一声 | 官 |
| `[laughs]` | 笑出声 | 官 |
| `[nervous laugh]` | 紧张地笑 | 社 |
| `[a quiet laugh of relief]` | 放心后轻声笑 | 拟 |
| `[laughter fading into speech]` | 笑声渐收，接着说话 | 拟 |
| `[a rueful smile in the voice]` | 带着无奈的笑意 | 拟 |

例句　`[smiling voice]你倒是挺会挑时间。`

## 呼吸与反应

只在听众应该听到反应的位置插入。平静句子通常可让模型自然换气，指令或新闻中避免加入身体反应。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[gasps]` | 倒吸一口气 | 官 |
| `[exhales]` | 呼气 | 官 |
| `[sighs]` | 叹气 | 官 |
| `[clears throat]` | 清嗓 | 官 |
| `[shaky inhale]` | 吸气时发颤 | 拟 |
| `[a small catch in the breath]` | 呼吸短暂一滞 | 拟 |
| `[short of breath, speaking quickly]` | 喘着气急促说话 | 拟 |
| `[breath settling]` | 呼吸恢复平稳 | 拟 |

例句　`门开了。[exhales]总算赶上了。`

## 哭泣与失控

先决定人物是在掩饰、失守还是恢复。全段持续哭泣会掩盖字音，在最难说出口的词附近才加强。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[fighting back tears]` | 强忍眼泪 | 拟 |
| `[holding back tears]` | 忍住哭腔 | 拟 |
| `[voice breaking]` | 声音破裂 | 拟 |
| `[crying]` | 哭着说 | 官 |
| `[starts crying]` | 开始哭泣 | 社 |
| `[trying to speak through sobs]` | 抽泣间努力说清 | 拟 |
| `[a tight, strained voice]` | 喉头发紧 | 拟 |
| `[voice steadying after tears]` | 哭过后逐渐说稳 | 拟 |

例句　`我答应过他，[voice breaking]一定会到的。`

## 动态情绪变化

一条提示概括一个方向。若变化必须落在特定词上，把新语气贴着那个词放。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[gradually growing impatient]` | 逐渐不耐烦 | 拟 |
| `[voice softening]` | 语气转柔 | 拟 |
| `[warmth turning to doubt]` | 从亲切转为怀疑 | 拟 |
| `[losing confidence with each word]` | 越说越没底气 | 拟 |
| `[growing brighter as it sinks in]` | 意识到好消息后声音渐亮 | 拟 |
| `[panic giving way to focus]` | 慌乱中开始专注 | 拟 |
| `[hesitation turning into resolve]` | 犹疑转为坚定 | 拟 |
| `[starting stern, ending gently]` | 开头严格，结尾变柔 | 拟 |

例句　`[gradually growing impatient]我再问一遍，谁拿了钥匙？`

## 长篇旁白

在段落开头确立声音，观点或叙事视角改变时再调整。长段保持声线稳定，少加显性的叹气和笑声。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[calm, intimate storytelling]` | 平静贴近的讲述 | 拟 |
| `[quiet, reflective narration]` | 轻声回望 | 拟 |
| `[slower, with restrained sadness]` | 稍慢，克制悲伤 | 拟 |
| `[clear, matter-of-fact narration]` | 清晰客观的叙述 | 拟 |
| `[conversational explanation, relaxed pace]` | 松弛口语化讲解 | 拟 |
| `[gently building suspense]` | 逐步引出悬念 | 拟 |
| `[bright but unforced introduction]` | 明快自然的开场 | 拟 |
| `[soft, unhurried closing line]` | 轻缓收尾 | 拟 |

例句　`[calm, intimate storytelling]从前，这条路只通往一户人家。`

## 角色与口音

先选匹配的基础音色。用户明确指定时才改变口音或使用夸张角色声，别改拼写模拟口音。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[a patient teacher, gently prompting]` | 耐心引导的老师 | 拟 |
| `[a host welcoming a familiar guest]` | 主持人迎接熟客 | 拟 |
| `[a tired night clerk, speaking quietly]` | 疲惫低声的夜班职员 | 拟 |
| `[a sports announcer building excitement]` | 越说越兴奋的赛事解说 | 拟 |
| `[a storyteller voicing a timid character]` | 讲述者演绎胆怯角色 | 拟 |
| `[British accent]` | 英式口音 | 官 |
| `[French accent]` | 法式口音 | 官 |
| `[Australian accent]` | 澳式口音 | 官 |

例句　`[a patient teacher, gently prompting]再看一眼，哪两个数一样？`

## 环境音效

只在用户明确要求相应音效时用。声音会进入语音轨道，时机和效果不保证。若需独立混音，保留干净的语音。

| 提示 | 中文含义 | 来源 |
| --- | --- | --- |
| `[footsteps]` | 脚步 | 官 |
| `[clapping]` | 拍手 | 官 |
| `[applause]` | 掌声 | 官 |
| `[light rain]` | 小雨 | 社 |
| `[wind rattling a window]` | 风吹窗响 | 拟 |
| `[a single soft knock]` | 一声轻敲 | 拟 |
| `[distant train whistle]` | 远处火车汽笛 | 拟 |
| `[pages turning softly]` | 轻轻翻页 | 拟 |

例句　`[footsteps]有人来了。`
