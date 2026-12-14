# 科研地图 | Research Starter Skills

[简体中文](../atlas/zh.md) · [English](../atlas/en.md) · [日本語](../atlas/ja.md) · [한국어](../atlas/ko.md) · [Español](../atlas/es.md) · [Français](../atlas/fr.md)

## 一条书签，六种研究场景

这幅图面向第一次做研究的同学。从左到右是圆规、图书馆、显微镜、手稿、审稿对话与讲台。它们分别对应研究设计、文献、实验与图表、论文写作、返修回复和科研工作流。红书签代表可追溯的联系，并非依次执行的步骤。四种标记提醒读者分清观察、推断、计划和待补依据。模型人物、实验装置和图表均为概念插画，不能当作软件界面、实测数据或研究结果。

- [无字原图](research-atlas.png)：由 YCC-Lover 委托，使用 Codex 内置 GPT Image 按下方提示词新绘。未使用原教程配图。旧版[产品详图](workflow-product.png)及其[来源](workflow-product.prompt.md)保持不变。
- [交互排版源文件](../atlas/index.html)：中、英、日、韩、西、法六种语言各含一个总入口示例及六个场景。只对地图和提问作本地化，未替换技能文件与调用名。例句是使用示范，不是模型实测答复。
- **离线使用**：[下载 main 分支源码](https://github.com/YCC-Lover/research-starter-skills/archive/refs/heads/main.zip)并完整解压，打开 `docs/atlas/index.html`。场景、切换语言和下载海报都在浏览器本地进行；原文链接指向 GitHub。不自动发送提问或调用模型。若浏览器限制剪贴板，可手动复制选中文字。
- **静态版制作**：六张 `atlas-*.png` 是交互页的海报排版。将浏览器视口设为 1120 × 960 CSS 像素、设备缩放系数 1.75，按 `#zh`、`#en`、`#ja`、`#ko`、`#es` 或 `#fr` 选语言，不选场景。给 `body` 添加 `poster` 类，等待字体和插画加载后截取 `.wrap`。字体、渲染环境和生成式插画会影响像素结果。各文件的尺寸与校验和见[清单](manifest.json)。
- 图标来自 [Lucide](https://lucide.dev/license)（lucide-static 1.91.0）。下列声明仅适用于其中的图标，不变更项目整体使用范围。

## GPT Image · 原始提示词

~~~text
Use case: original editorial product illustration, the central artwork on the cover of a multilingual, premium research field guide. Create a spectacularly beautiful physical handcrafted POP-UP BOOK in a photograph, in a VERY WIDE panoramic landscape aspect ratio 2.45:1. Art direction: contemporary Swiss design meets meticulous hand-cut architectural paper engineering and Japanese book arts. This must look like a premium macro studio photograph of an actual piece of tactile design, fascinating even without any text. NO TYPE OR LETTERS ANYWHERE. Full scene on a PURE WHITE seamless white studio tabletop, with bright airy natural illumination cast from upper left and pale cool contact shadows. No horizon. Frame the entire object, nearly edge to edge, its spine pointing straight at us, open to an expansive double-page spread horizontally, a subtle three-quarter front view so both book pages and upright objects are visible, CENTERED. The outside edges of the image must fade naturally to clean paper white, the backdrop must be pure white. Do not crop the book or props. Only a little white space on the top and bottom. The book has a rich midnight teal linen hardcover, many crisp ivory layered pages, and a striking vermilion scarlet flat silk bookmark hanging down from the center fold. The ENORMOUS magical pop-up landscape growing directly from the book's pages is the focus. It forms a single connected academic world, lively, intelligent and intricate but legible at a small size.
The story: one continuous elegant red paper ribbon weaves through the model like an evidence trail, leads the viewer from discovery to research communication. It arcs and dips between the sculptural objects, thin, confident, contemporary, NOT arrows, unmistakably three-dimensional. Quiet sculpted foothills made of thin offset contour paper layers in dark petrol teal, mineral turquoise, pale mint, ivory; a few deep ink blue and saffron accents; vivid vermilion only for the ribbon and a few details. In the center-back a dramatic sculptural peak of cascading fanned folded white paper folios with angular origami ridgelines like an abstract mountain emerging from the spread and a single tiny vermilion flag at its highest peak.
Arrange EXACTLY SIX clearly differentiated main vignettes like places in this connected paper world. All six equally readable, spread across the book, no dividers. On the LEFT page: 1) far left a beautiful brass drawing compass opened on a geometric plan with little connected paper points, 2) behind it an architectural miniature library with rows of books in teal with one large magnifying glass leaning against them, 3) near the spine left a recognizable fine white-and-ink microscope and a cut paper data chart of three teal columns. On the RIGHT page: 4) near spine right a tall ivory manuscript page with a huge diagonally poised fountain pen with a polished brass nib, 5) a pair of overlapping coral and teal dialogue paper speech shapes with a white check mark signifying revisions, 6) far right a small seminar venue with a paper projection screen showing a single simple red trend line, a little speaker at a lectern and two seated attendees, with small steps. Add a few beautifully crafted tiny cut-paper human researchers in different natural poses for scale, one reading on a stair, one ascending the paper path, two in discussion. They should feel like sophisticated scale-model miniatures rather than cartoons. A few sculpted folded paper trees as restrained punctuation along paths. The perspective and the red evidence trail tie everything together. Every object unmistakably MADE OF CUT, CREASED AND GLUED PAPER with slight textile fiber, edge details, micro-shadow, scale and dimension. Refined, museum model quality. Sharp focus and tactile surface across the whole panorama, beautifully composed.
STRICT: no writing, no printed words, no letterforms, no placeholder characters, no legible labels or numbers, no signs, no title, no border, no badges, no logos, no watermark, no frames, no user interface, no flat diagram, no arrowheads, no impossible glowing lights, no glass neon screens. Use tiny plain stylized geometric ink strokes where needed to evoke writing. It is one exquisite immersive paper scene emerging from one real hardcover book.
~~~

## Icon notices

~~~text
ISC License

Copyright (c) 2026 Lucide Icons and Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

---

The following Lucide icons are derived from the Feather project:

airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down, arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar, cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle, clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down, corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link, feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize, meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2, navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar, smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x, zoom-in, zoom-out

The MIT License (MIT) (for the icons listed above)

Copyright (c) 2013-present Cole Bemis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~
