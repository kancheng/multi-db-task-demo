# TriDB Task Engine

A full-stack task management system with a unified RESTful API that can switch between `MariaDB`, `PostgreSQL`, and `MongoDB` without changing business logic.

> 基於實驗測試的專案，該專案基本目的在於測試跟驗證。

## Features

- Unified Flask API (`/api/tasks`) with full CRUD
- Repository pattern abstraction for multi-database backend switching
- Runtime database selector via query param: `?db=maria|postgres|mongo`
- Vue + Vite + Tailwind frontend
- Responsive task UI: list/create/edit/delete/status toggle
- Consistent API response format:

```json
{
  "status": "success",
  "message": "ok",
  "db": "postgres",
  "data": []
}
```

## Project Structure

```text
backend/
  app.py
  config/db_selector.py
  repositories/
    base_repo.py
    maria_repo.py
    postgres_repo.py
    mongo_repo.py
  routes/task_routes.py
  services/task_service.py
  requirements.txt
frontend/
  src/App.vue
  src/main.js
  src/style.css
```

## Backend Setup (Flask)

1. Go to backend:
   - `cd backend`
2. Create virtual environment and activate it
3. Install dependencies:
   - `pip install -r requirements.txt`
4. Copy env:
   - `copy .env.example .env` (Windows)
5. Update `.env` with your database credentials
6. Start server:
   - `python app.py`

Default API: `http://localhost:5000`

## Database Import (Schema + Seed Data)

The project includes ready-to-import scripts for all 3 databases:

- `database/postgres/init_postgres.sql`
- `database/mariadb/init_mariadb.sql`
- `database/mongodb/init_mongodb.js`

### 1) PostgreSQL import

```powershell
psql -U postgres -f database/postgres/init_postgres.sql
```

### 2) MariaDB import

```powershell
mysql -u root -p < database/mariadb/init_mariadb.sql
```

### 3) MongoDB import

```powershell
mongosh < database/mongodb/init_mongodb.js
```

After import, you can call:

- `GET /api/tasks?db=postgres`
- `GET /api/tasks?db=maria`
- `GET /api/tasks?db=mongo`

For Windows full step-by-step guide (based on local absolute paths), see:

- `docs/three-database-setup-guide-zh-TW.md`

One-command setup script:

- `database/setup_all_databases.ps1`

## 文件

### 已完成項目

- 新增一鍵初始化腳本：`database/setup_all_databases.ps1`
  - 依指定路徑執行：
    - `F:\PostgreSQL\18\bin\psql.exe`
    - `F:\xampp\mysql\bin\mysql.exe`
    - `F:\MongoDB\mongosh-2.8.2-win32-x64\bin\mongosh.exe`
  - 依序匯入三份初始化檔（`postgres` / `maria` / `mongo`）
- 新增完整中文教學文件：`docs/three-database-setup-guide-zh-TW.md`
  - 前置檢查
  - 三庫分開匯入指令
  - 一鍵匯入指令
  - 三庫驗證查詢
  - API 驗證方式
- 更新 `README.md`
  - 加入教學文件入口
  - 加入一鍵腳本入口

### 直接可用指令

在專案根目錄 `F:\xampp\htdocs\multi-db-task-demo` 執行：

```powershell
powershell -ExecutionPolicy Bypass -File ".\database\setup_all_databases.ps1"
```

執行完成後可測試：

- `http://localhost:5000/api/tasks?db=postgres`
- `http://localhost:5000/api/tasks?db=maria`
- `http://localhost:5000/api/tasks?db=mongo`

如果你要，我可以下一步再幫你做一個 `start_all.ps1`，把「啟動三個 DB + Flask + 前端」整合成一鍵啟動。

## Frontend Setup (Vue)

1. Go to frontend:
   - `cd frontend`
2. Install dependencies:
   - `npm install`
3. Start dev server:
   - `npm run dev`

Default app: `http://localhost:5173`

## API Endpoints

- `GET /api/health`
- `GET /api/tasks?db=postgres`
- `GET /api/tasks/<id>?db=mongo`
- `POST /api/tasks?db=maria`
- `PUT /api/tasks/<id>?db=postgres`
- `DELETE /api/tasks/<id>?db=mongo`

## Task Schema

- `id` (string)
- `title` (required)
- `description` (optional)
- `status` (`pending` or `done`)
- `created_at` (ISO datetime)

## Notes

- SQL repositories auto-create `tasks` table if missing
- Mongo repository uses `tasks` collection
- Set default DB with `DB_TYPE` in backend `.env`
