# CAIQのドメインとチェックリスト項目の対応（目安）

CAIQ（Consensus Assessment Initiative Questionnaire）は、CSAのCloud Controls Matrix（CCM）の管理策ごとに、事業者が Yes／No／NA と実装内容を答える自己評価の質問票。
CAIQの質問IDは `CEK-03.1` のように「ドメイン略号-管理策番号.枝番」になっている。

下の表は、チェックリストの項目を調べるときにCAIQのどのドメインを見ればよいかの目安。
項目と質問は1対1には対応しないので、ドメイン内の質問を読んで、項目の確認観点に答えているものを選ぶ。

## CAIQ v4（CCM v4）

v4.1.0は17ドメイン・283問。ドメイン名は各行の「CCM Domain Title」列でも確かめられる。

| CAIQドメイン | 内容 | 主に関係するチェックリスト項目 |
|---|---|---|
| A&A（Audit & Assurance） | 監査・第三者評価 | No.2 第三者認証、No.3 セキュリティ情報の開示 |
| AIS（Application & Interface Security） | アプリ・APIのセキュリティ、セキュア開発 | No.42 セキュアな開発（AIS-04〜07）、No.52 APIの認証 |
| BCR（Business Continuity Management & Operational Resilience） | 事業継続、バックアップ、冗長化 | No.31 バックアップ（BCR-08）、No.47 冗長化・災害対策（BCR-09〜11） |
| CCC（Change Control & Configuration Management） | 変更管理 | No.41 パッチ適用方針、No.49 計画メンテナンス |
| CEK（Cryptography, Encryption & Key Management） | 暗号化と鍵管理 | No.26 通信の暗号化、No.27 保存データの暗号化、No.28〜29 暗号鍵管理 |
| DCS（Datacenter Security） | データセンターの物理セキュリティ | No.50 データセンターの物理セキュリティ |
| DSP（Data Security & Privacy Lifecycle Management） | データの分類・保管場所・削除・プライバシー | No.6〜7 データ保管場所、No.9 データの権利と二次利用、No.33 解約時のデータ削除、No.34〜35 情報漏えい対策機能 |
| GRC（Governance, Risk & Compliance） | セキュリティ方針、リスク管理、法令対応 | No.3 セキュリティ情報の開示、No.13 業界固有の規制・基準 |
| HRS（Human Resources） | 従業員の採用・教育・退職、守秘義務 | No.11 秘密保持義務、No.51 従業員の管理 |
| IAM（Identity & Access Management） | 認証、権限、特権アクセス | No.16〜24 認証・アカウント管理、No.25 事業者従業員による顧客データアクセス |
| IPY（Interoperability & Portability） | データの持ち出し、相互運用 | No.5 サービス終了時の取り決め、No.32 データのエクスポート、No.53 外部アプリ連携の制御 |
| I&S（Infrastructure Security）※v4.0.xでは IVS（Infrastructure & Virtualization Security） | 基盤・ネットワーク防御・テナント分離・本番と開発の分離 | No.20 アクセス元制限、No.30 テナント分離（I&S-06）、No.35 情報漏えい対策機能（I&S-03 ネットワークセキュリティ、I&S-09 ネットワーク防御） |
| LOG（Logging & Monitoring） | ログの取得・保護・監視 | No.36 監査ログの取得、No.37〜38 ログの保管・連携、No.39 不正アクセスの検知 |
| SEF（Security Incident Management, E-Discovery & Cloud Forensics） | インシデント対応・通知（SEF-08）・調査協力 | No.43 インシデント発生時の通知、No.44 インシデント対応体制と実績、No.45 調査への協力 |
| STA（Supply Chain Management, Transparency & Accountability） | 再委託先管理、責任分界、顧客との契約 | No.4 再委託先の開示、No.12 規約変更の条件、No.46 SLA |
| TVM（Threat & Vulnerability Management） | 脆弱性管理・診断 | No.40 脆弱性診断・ペネトレーションテスト、No.41 パッチ適用方針 |
| UEM（Universal Endpoint Management） | 事業者側の端末管理 | 直接対応する項目はない（No.25・No.51の補足として読む） |

## CAIQ v3.1（CCM v3.0.1）の場合

古い版はドメイン名が違う。主な読み替え：

| v3.1 | v4での相当 |
|---|---|
| AAC（Audit Assurance & Compliance） | A&A |
| EKM（Encryption & Key Management） | CEK |
| DSI（Data Security & Information Lifecycle Management） | DSP |
| GRM（Governance and Risk Management） | GRC |
| IVS（Infrastructure & Virtualization Security） | IVS（v4.1ではI&S） |
| MOS（Mobile Security） | UEM |
| SEF（Security Incident Management, E-Discovery & Cloud Forensics） | SEF |
| STA（Supply Chain Management, Transparency and Accountability） | STA |
| TVM（Threat and Vulnerability Management） | TVM |
| BCR／CCC／DCS／HRS／IAM／IPY／AIS | 同名のドメイン |

## CAIQでは確認できない項目

次の項目はCAIQに対応する質問がないか、あっても契約条件までは分からない。公開資料・契約書類・質問票で確認する。

- No.1 提供事業者の実在性・事業継続性
- No.8 準拠法・管轄裁判所、No.10 保険への加入状況、No.14 最低契約期間、No.15 解約条件（契約書類で確認）
- No.46 SLA の稼働率の数値・返金条件（STAで「SLAがある」と答えていても、数値は SLA 本文で確認）
- No.48 障害情報の公開（ステータスページで確認）
- No.54 生成AI機能の取扱い（CAIQの対象外。CSAの「STAR for AI」に掲載があれば参考にする）
- No.55〜60 分類K（利用部門内で確認）
- プランごとの機能差（SSO・監査ログ・IP制限が申請プランで使えるか）。CAIQはサービス全体として答えていることが多い
