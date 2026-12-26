# 知了 · Matchout 自用版

沿用 [大侠阿木的知了](https://github.com/daxiaamu/Zhiliao)，仅替换「隐藏推荐页置顶热门」一个功能。保留上游界面、其他开关、兼容配置及知乎作用域。感谢 [shatyuka](https://github.com/shatyuka/Zhiliao) 与上游维护者。

## 安装与回退

在 [构建记录](https://github.com/Matchout/Zhiliao/actions/workflows/personal-build.yml) 里选择 master 的成功签名构建，下载 **Zhiliao-personal**。校对 build.txt 的 APK 摘要和证书指纹。build-input 是供流水线内部交接的中间文件，不能用来升级。

换签前保存设置截图，确认新旧安装包都已下载。首次换签需卸载旧版知了，再安装新模块、在 LSPosed 中确认作用域为知乎并重启知乎。无需卸载知乎或清除知乎数据。后续同一签名、版本码未降低时可覆盖安装。

[旧版 APK 与发布记录](https://github.com/Matchout/Zhiliao/releases/tag/personal-20261220-01b9563f8f9149da5aa7c3e1cb5765fb06009f53) · [旧分支](https://github.com/Matchout/Zhiliao/tree/rollback/personal-20261220)。旧版使用另一张证书，回退也需要卸载知了。保留原件，不重新运行旧签名流程。

- 旧版 APK SHA-256 `860c1bf6c35b25e6c05bd6e2fa8f98ce9297c8aa54874188c449d4bcf68f8a56`
- 旧证书 SHA-256 `94e4694e1ca6844fe199060f418a7f53f1a5f7e2d189a1d4589461c88fa7d515`

## 维护边界

工作流检出 [已审核的上游提交](personal/upstream.env)，仅把 [个人补丁](patches/zhiliao/FeedTopHotBanner.java) 放入该副本参与编译。仓库根目录的 app 是历史快照，直接在根目录编译不能得到个人版。补丁只在总开关和置顶热门开关同时打开时处理推荐刷新结果，仅当列表首项为 FeedTopHot 时才移除它。禁止拦截共用的账号数据解析过程。

- 每天检查上游，结果见 Actions 摘要。不会自动合并、签名或发布未经审核的上游。原始过滤文件变动时检查会报错，先评估上游是否已修复登录问题。
- 更新时先在 maintenance/personal-zhiliao 复核差异，再更新 personal/upstream.env 的提交和原文件 Git 对象 ID。不要只刷新摘要来绕过检查。补丁、测试、签名配置或工作流变动都会触发构建，纯文档改动不触发。测试分支只用一次性测试密钥，不交付测试签名包。
- 正式签名由独立任务使用 Actions Secret `SIGNING_KEY`，请离线备份独立的随机密钥。初次登记时 pending 仅输出证书指纹。核对后将公开指纹写入 [certificate.sha256](personal/certificate.sha256)。密钥缺失或指纹不符时停止，不使用缓存密钥，不自动换签。
- 每次构建运行上游单元测试和个人过滤测试。真机需另行确认推荐刷新、普通回答、消息和账号页正常，开关关闭可恢复，强停重开后仍保持登录。记录知乎版本、渠道和观察时长。模拟测试不能证明真实登录长期稳定。
