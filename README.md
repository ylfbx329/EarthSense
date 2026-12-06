## 环境配置

```shell
conda env create -f env.yaml
conda env update --file env.yaml --prune
```

## 数据获取

### Landsat

- [数据下载教程](https://storymaps.arcgis.com/stories/fb11ad0aad974f98945ed7e2fc3846a1)

- []

## 数据库

### PostgreSQL

- 启动 `Start-Service postgresql-x64-18`
- 停止 `Stop-Service postgresql-x64-18`
- 重新启动 `Restart-Service postgresql-x64-18`

### alembic

- 初始化 `alembic init alembic --template async`
- 生成更新脚本 `alembic revision --autogenerate -m "数据库更改"`
- 更新数据库 `alembic upgrade head`
- 适配自定义类型
    - 在 `alembic/script.py.mako` 里添加 `import src`

## Git

- 添加文件 `git add .`
- 撤销添加的所有文件 `git reset`