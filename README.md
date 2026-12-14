# ZhiJi-Release

织记（ZhiJi）Android 安装包的公开更新发布库：**只放 APK 发布资产、更新清单和 Pages 下载页**，不保存源码、开发记录、发布流程或签名材料。

## 下载最新版本

默认从 [稳定版下载页](https://zhiji.yiling.win/downloads/) 更新。需要提前体验可使用 [测试版下载页](https://zhiji.yiling.win/testing/)。两个渠道均从 [Releases](https://github.com/youyoudezhuzhu/ZhiJi-Release/releases) 获取原签名 APK，Android 只允许覆盖安装更高版本号的包。升级前建议做完整备份。

- 包名：`com.zhiji.yz`
- 签名：固定为原证书。出现签名不一致时，请先核对下载来源和当前安装包的签名。

## 仓库内容

- Release 资产：APK、`SHA256SUMS-<版本>.txt`、`update-manifest.json`
- Pages 站点文件：`docs/index.html` 是产品介绍，`docs/downloads/index.html` 是下载页，`docs/dl/` 放更新清单与校验文件
- 更新清单副本：`updates/stable.json`、`updates/test.json`
- `docs/dl/latest.apk` 与 `docs/dl/latest-test.apk` 由 Pages artifact 提供，**不进入 git**。

## 说明

- 本仓库不保存源码、不接收 Issue；问题反馈请在 App 内「设置 → 数据与支持 → 问题反馈」记录并导出诊断包。
- 这是公开仓库，请勿提交或发布任何 Token、密钥、密码、本机路径、私有链接或用户数据。
