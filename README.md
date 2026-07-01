# 映析：长视频内容分析

视频在访问者的浏览器本地读取和抽帧，不会上传原视频。点击“生成 PPT”时，浏览器只把已筛选的截图和分析结果发送到本站后端，用于即时生成 PPTX。

## 部署到 Render

1. 把本目录上传到一个 GitHub 仓库。
2. 在 Render 中选择 **New → Blueprint**。
3. 连接该仓库；Render 会读取 `render.yaml` 并创建网站。
4. 部署完成后获得 `https://项目名.onrender.com` 公共网址。

## 本地启动

Windows 上双击 `启动网站.bat`。
