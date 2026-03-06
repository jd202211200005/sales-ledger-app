import os
import sys
from pathlib import Path
import webbrowser
from streamlit.web import cli as stcli


def get_app_path() -> Path:
    """
    在两种场景下都能正确找到 app1.py：
    1）源码方式运行（python run_app1.py）——使用当前文件所在目录
    2）PyInstaller 打包后的 exe 运行——使用临时解包目录 sys._MEIPASS
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_dir = Path(sys._MEIPASS)
    else:
        base_dir = Path(__file__).resolve().parent
    return base_dir / "app1.py"


if __name__ == "__main__":
    app_path = get_app_path()

    # 通过环境变量关闭开发模式；端口交给 Streamlit 自动选择
    os.environ.setdefault("STREAMLIT_GLOBAL_DEVELOPMENT_MODE", "false")

    # 等价于：streamlit run <绝对路径>\app1.py
    sys.argv = ["streamlit", "run", str(app_path)]

    sys.exit(stcli.main())