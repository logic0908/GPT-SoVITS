# Text Prompt Singing Style Converter

基于文本提示词控制的歌声风格转换系统原型，包含前端交互界面与后端服务。

## 项目结构

- `backend/` FastAPI 服务（上传、分离、风格转换、音频输出）
- `frontend/` 单页 Web 界面（上传、波形可视化、提示词与转换控制）

## 本地运行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

浏览器打开 `http://localhost:8000`，使用任意静态服务器托管 `frontend/index.html`，或将其放到同域后通过反向代理访问。

## 说明

目前 `backend/processing.py` 采用占位实现：
- `separate_vocals` 将输入音频直接复制到人声输出路径。
- `convert_with_style` 根据提示词与强度生成结果文件名并复制音频。

将 Demucs 与 So-VITS-SVC 集成时，可替换上述函数逻辑。
