# 三資料庫建立與教學 Windows 版

- PostgreSQL：`F:\PostgreSQL\18\bin\psql.exe`
- MongoDB Shell：`F:\MongoDB\mongosh-2.8.2-win32-x64\bin\mongosh.exe`
- XAMPP / MariaDB：`F:\xampp\mysql\bin\mysql.exe`

專案路徑：

- `F:\xampp\htdocs\multi-db-task-demo`

---

## 1) 前置確認

請先確認：

- PostgreSQL 服務已啟動
- MongoDB 服務（`mongod`）已啟動
- XAMPP 的 MySQL(MariaDB) 已啟動

---

## 2) 匯入檔位置

已準備好三份初始化檔（包含建立資料庫、建立 tasks、匯入範例資料）：

- PostgreSQL：`database/postgres/init_postgres.sql`
- MariaDB：`database/mariadb/init_mariadb.sql`
- MongoDB：`database/mongodb/init_mongodb.js`

---

## 3) 單獨匯入（三個資料庫分開跑）

請先切到專案根目錄：

```powershell
cd F:\xampp\htdocs\multi-db-task-demo
```

### PostgreSQL

```powershell
& "F:\PostgreSQL\18\bin\psql.exe" -U postgres -f "database\postgres\init_postgres.sql"
```

### MariaDB（XAMPP）

```powershell
Get-Content "database\mariadb\init_mariadb.sql" | & "F:\xampp\mysql\bin\mysql.exe" -u root
```

如果 root 有密碼，改用：

```powershell
Get-Content "database\mariadb\init_mariadb.sql" | & "F:\xampp\mysql\bin\mysql.exe" -u root -p
```

### MongoDB

```powershell
Get-Content "database\mongodb\init_mongodb.js" | & "F:\MongoDB\mongosh-2.8.2-win32-x64\bin\mongosh.exe"
```

---

## 4) 一鍵匯入（三庫一次完成）

專案已提供腳本：

- `database/setup_all_databases.ps1`

執行方式：

```powershell
cd F:\xampp\htdocs\multi-db-task-demo
powershell -ExecutionPolicy Bypass -File ".\database\setup_all_databases.ps1"
```

---

## 5) 驗證資料是否成功

### PostgreSQL 驗證

```powershell
& "F:\PostgreSQL\18\bin\psql.exe" -U postgres -d multi_db_task -c "SELECT id,title,status FROM tasks ORDER BY id;"
```

### MariaDB 驗證

```powershell
& "F:\xampp\mysql\bin\mysql.exe" -u root -D multi_db_task -e "SELECT id,title,status FROM tasks ORDER BY id;"
```

### MongoDB 驗證

```powershell
& "F:\MongoDB\mongosh-2.8.2-win32-x64\bin\mongosh.exe" --eval "use('multi_db_task'); db.tasks.find({}, {title:1,status:1}).pretty()"
```

---

## 6) API 驗證（搭配本專案後端）

啟動 Flask 後，可測試：

- `GET /api/tasks?db=postgres`
- `GET /api/tasks?db=maria`
- `GET /api/tasks?db=mongo`

範例（PowerShell）：

```powershell
curl "http://localhost:5000/api/tasks?db=postgres"
curl "http://localhost:5000/api/tasks?db=maria"
curl "http://localhost:5000/api/tasks?db=mongo"
```
