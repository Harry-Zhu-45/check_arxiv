# README

在 Windows 检查 edge 浏览器收藏夹中的 arxiv 文章是否发表 （通过是否含有 DOI 这一项来判断）

## 安装依赖

使用 [uv](https://uv.doczh.com/getting-started/installation/#_1) 管理 python 环境

安装 uv 的命令

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

安装 python 依赖的命令

```powershell
uv sync
```

## 快速使用

如果已经使用过，会存在一些中间文件，在下一次运行前清理文件的命令

```powershell
.\clean.bat
```

运行命令，开始检查

```powershell
.\check_arxiv.bat
```

如果因为网络问题遇到失败，可以重复运行直到完全成功。

运行完成后可以在 `arxiv_published.txt` 看到已经发表的 arxiv 文章的链接。

## 参考内容

参考了 <https://www.php.cn/faq/1516617.html> 提到的命令行方法
