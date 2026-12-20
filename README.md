# ClientFlow · 客户跟进小系统

专为 Git / MySQL / 云部署 三项基本功练习设计的最小可用项目：
Flask 网页 + MySQL 8，4 个页面：客户列表（搜索）、新增客户、客户详情（跟进记录）、统计看板。

## 目录说明

| 文件 | 作用 |
|---|---|
| `app.py` | 全部后端逻辑（约 170 行，可以读懂） |
| `schema.sql` | 建库建表脚本 |
| `seed.sql` | 12 条客户 + 20 条跟进的练习数据 |
| `templates/` | 5 个页面模板 |
| `.env.example` | 配置模板；复制成 `.env` 后填真实密码，`.env` 不会被提交到 Git |
| `requirements.txt` | Python 依赖 |

## 本地启动（MySQL 就绪后）

```bash
cd D:\ai\专业级AI编程\学习资料\实战补课\clientflow

# 1. 建库建表 + 导入练习数据（只需做一次；PowerShell 也适用）
mysql -u root -p --default-character-set=utf8mb4 -e "source schema.sql"
mysql -u root -p --default-character-set=utf8mb4 clientflow -e "source seed.sql"

# 2. 创建虚拟环境并安装依赖（只需做一次；不激活也能直接用）
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3. 配置连接：复制 .env.example 为 .env，填入 MySQL 密码
copy .env.example .env

# 4. 启动
.\.venv\Scripts\python app.py
# 浏览器打开 http://127.0.0.1:5000
```

## 服务器上启动（Ubuntu 24.04）

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
gunicorn -w 2 -b 127.0.0.1:8000 app:app
```

详细步骤、练习任务与验收清单见上一层的《AI编程补课手册》。



我现在正在学习git，感觉git比较麻烦



```呵呵
# 打开 README.md，加一行：- 我在另一台电脑上也能拉代码
```



这一行是演练 2 用来练习 reset --soft 的临时改动。
