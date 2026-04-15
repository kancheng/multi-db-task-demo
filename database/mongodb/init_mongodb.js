// TriDB Task Engine - MongoDB init script
// Usage:
//   mongosh < database/mongodb/init_mongodb.js

use("multi_db_task");

db.tasks.drop();

db.tasks.insertMany([
  {
    title: "Build Flask API",
    description: "Implement core RESTful endpoints",
    status: "done",
    created_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000)
  },
  {
    title: "Setup MongoDB collection",
    description: "Create tasks collection and test CRUD flow",
    status: "done",
    created_at: new Date(Date.now() - 4 * 24 * 60 * 60 * 1000)
  },
  {
    title: "Connect PostgreSQL repository",
    description: "Implement Postgres repository pattern adapter",
    status: "pending",
    created_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000)
  },
  {
    title: "Create Vue dashboard",
    description: "Build task list and create/edit modal",
    status: "done",
    created_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
  },
  {
    title: "Add DB switch selector",
    description: "Support maria/postgres/mongo from UI",
    status: "pending",
    created_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000)
  }
]);

print("MongoDB seed import completed.");
