# Reproducible procedural art / 可复现程序化美术

Author / 作者 **[xixing404-pixel](https://github.com/xixing404-pixel)** · [GPL-3.0-only](LICENSE)

## Run locally / 本地运行

Verified environment / 已验证环境: Python 3.12.10, NumPy 2.5.4, Pillow 13.0.0 (Windows x64). No network, API, assets, extra dependency or installation is required if these packages are already available.

~~~sh
python classic_art.py --output new-art
python classic_art.py --output repeat-art --seed 815027
python classic_art.py --output sample-a --variant A --preview
python classic_art.py --output sample-b --variant B --preview
~~~

The first two commands produce the selected five runtime files at 1440×1440 and 960×960. The preview commands downsample the render to 720/480 px, and must not be used as runtime replacements. Output must be a new or empty directory; existing files and direct symlink/junction output directories are refused. The script writes files exclusively; it never takes images or previous textures as input. For another suite, try an explicit unsigned integer seed.

前两条命令使用默认固定种子，按正式分辨率生成五图；后两条为小尺寸 A/B 预览，不应作为正式贴图使用。输出必须是新建或空目录，拒绝覆盖已有文件、直接符号链接和联接输出目录。脚本不读取任何旧图或外部素材。可用独立整数种子拓展设计。运行游戏不需要 Python。

## Architecture / 算法结构

1. Field: independent seeded 96³ lattice of signed values, quintic interpolation, octave bands with separate offsets. Sampling on unit-sphere normals avoids longitude map seams.
2. Sphere: orthographic projection, shared upper-left key light, near-rim atmosphere for atmospheric worlds (no atmosphere for Luna), relief from screen-space height gradients.
3. World layers: domain warping, terrain palettes keyed to elevations/moisture, cloud vortices, geological fault fields, ice boundaries and multi-scale crater bowls/rims.
4. Sky: two-dimensional cross-section of independent lattice fields, diffuse diagonal dust, subtle analytic spiral and seeded star magnitudes.
5. Export: deterministic RGB WebP, quality 90 (sky) / 91 (worlds), method 6. The game uses the five existing filenames and clips the spheres in Canvas; no game logic changes.

Field 用独立种子格点、五次插值与多频带采样；Sphere 通过正交投影与共用光向生成球体光影。每颗星球单独构建地质、颜色、光照和天气，灰月不添加程序化大气。深空采用扭曲多频数学场、解析星系和星等分布。生成输出 RGB WebP，保留现有接口与分辨率。

## Selected art direction / 选型

Sky A: restrained diagonal nebula, central negative space; Azure B: large vortex and coastal continents; Rubra A: terrain fissures and warm strata; Glacia B: distinct dark ice-ocean basin; Luna A: varied impact basins with softer rim albedo. A/B previews were compared and relief refined before full-size export. The final output is intentionally science-fiction illustration, not a realistic astronomical map.

深空 A 保持低亮度留白；蔚蓝 B 云旋涡和海岸清晰；赤砂 A 断层与岩层；霜境 B 深色冰下海域；灰月 A 多尺度撞击坑及克制环缘。经两轮预览对比与浮雕强度调整后生成正式资源。为科幻艺术表达，而非真实天体影像。

The five supplied WebPs matched byte for byte in three runs in the recorded environment. Encoders and platforms can differ. See [hashes](ASSETS.md) and [license scope](LICENSING.md).

在记录的环境中，三次生成的五张贴图逐字节一致。不同平台或编码器可能产生差异。参见[哈希](ASSETS.md)与[许可范围](LICENSING.md)。
