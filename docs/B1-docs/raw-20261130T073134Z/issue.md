---
schema_version: '1'
local_id: raw-20261130T073134Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IKYZ5R
    url: https://gitee.com/zhaoquan/freely/issues/IKYZ5R
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-30T07:31:35Z'
updated_at: '2026-11-30T15:31:46+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P1
---

# fix: Windows Git Bash fresh-clone bootstrap fails

workflow_kind: fix



## fix: Windows Git Bash fresh-clone bootstrap fails



| Field | Value |

|-------|-------|

| local_id | `raw-20261130T073134Z` |

| kind | `raw` |

| phase_state | `proposed` |

| canonical | `none` |

| created | 2026-11-30T07:31:35Z |

| updated | 2026-11-30T07:31:35Z |



---



> **Freely ÖÎÀí**£ºÕâÊÇ raw issue `raw-20261130T073134Z`¡£ʵÏÖǰÇëÓÃ `wt-create --raw-key 20261130T073134Z` ´´½¨רÊô¹¤λ£¬ȷ±£´úÂëÐ޸ÄÔڰüº¬´Ë raw-key µķÖ֧ÉϽøÐС£



## ¸ùÒò



ÔÚ Windows 10 + Git Bash 5.2 + Python 3.13 µÄȫÐ¿Ë¡ÖУ¬Freely µıê׼³õʼ»¯Á´·´æÔڶà¸öÏ໥×è¶ϵÄȱÏݣº



1. freely init Ôڴ´½¨ .freely/config.toml ǰûÓд´½¨ .freely Ŀ¼£¬ֱ½ӱ¨ cp: No such file or directory¡£

2. δ³õʼ»¯²ֿâִÐÐ freely doctor ÇҲ»´« --project ʱ£¬resolve_project_or_fail ÔÚ set -u Ï¶Áȡδ¸³ֵµÄ candidate£¬±¨ candidate: unbound variable¡£

3. init ½« PROJECT_ROOT д³É D:/code/my-freely/freely£¬µ« load_config ֻ½ÓÊÜÒÔ / ¿ªͷµÄ·¾¶£¬Ëæº PROJECT_ROOT must be an absolute path in config¡£

4. init Éú³ɵÄ skip_ibm_gate.allowed_paths ±»ÐòÁл¯Ϊ×ַû´®£¬config_schema ±¨¸æ expected list[str], got str¡£

5. freely-package --version auto --activate ½« Python Éú³ɵÄ Windows ¾ø¶Ô·¾¶ֱ½ӽ»¸ø Bash ·¾¶ÊØÎÀ£¬Î output outside C:\Users\...

ersions£¬Î޷¨Íê³ɰ²װ¼¤»

6. README δÉùÃ÷ PyYAML£¬feedback ¹¹Ôì raw metadata ʱֱ½Ó ModuleNotFoundError: No module named yaml£¬doctor/init ҲûÓÐÒÀÀµԤ¼졣



## ӰÏì



ÐÂ Windows Óû§°´ README ¿ìËٿªʼÎ޷¨Íê³É init¡¢doctor¡¢°²װºͺóÐø×ÔÖοª·¢£»±ØÐëÊֹ¤´´½¨Ŀ¼¡¢Ð޸ÄÅäÖá¢°²װδÉùÃ÷ÒÀÀµ»òÈƹý·¾¶ÊØÎÀ£¬Υ±³ Freely µĹ淶»¯¹·Á¸¿ª·¢ҪÇ



## ¸´ÏÖ



ÔÚ D:/code/my-freely/freely ȫÐ¿Ë¡ÇҲ»´æÔÚ .freely ʱ£º



- freely doctor --project /d/code/my-freely/freely ¡ú candidate: unbound variable£¨²»´« project ʱ£©

- freely init --project /d/code/my-freely/freely --intent /d/code/my-freely/freely/docs/PROJECT_INTENT.md --constitution /d/code/my-freely/freely/docs/CONSTITUTION.md ¡ú cp: cannot create regular file .../.freely/config.toml: No such file or directory

- Êֹ¤´´½¨ .freely ºóÖØÅÜ init ¡ú ƽ̨ÅäÖÃÃŽû£»ÅäÖÃ github ºó doctor ¡ú PROJECT_ROOT must be an absolute path in config£¬ͬʱ config_schema INVALID¡£

- freely-package --version auto --activate --bin C:/Users/chatterzhao/bin/freely ¡ú output outside C:\Usersatterzhao\.freely/versions: /20261130T0333Z-nightly

- δ°²װ PyYAML ʱ freely feedback ¡ú ModuleNotFoundError: No module named yaml¡£



## Ð޸´·½°¸



ÔÚ Bash/Python ±߽罨Á¢ͳһµÄ Windows/Git Bash ·¾¶¹淶»¯²㣻init Ïȴ´½¨״̬Ŀ¼²¢Õýȷ³õʼ»¯¾ֲ¿±äÁ¿£»ÅäÖÃдÈ뱣Áô TOML ÀàÐͣ»package µÄ HOME¡¢OUTPUT¡¢BIN_LINK ÔÚͬһ·¾¶±íʾÌåϵÖбȽϣ»ÉùÃ÷²¢Ԥ¼ì PyYAML µÈÔËÐÐÒÀÀµ¡£²¹³ä fresh-clone Windows ¶˵½¶˲âÊԣ¬¸²¸Ç init¡¢doctor¡¢feedback¡¢wt-create ºÍ package activate£¬ȷ±£ macOS/Linux ÐÐΪ²»»ØÍˡ£



## ÑéÊÕ



- ȫÐÂ Windows ¿Ë¡ÎÞÐèÊֹ¤½¨Ŀ¼»ò¸ÄÅäÖü´¿ÉÍê³É init Óë doctor¡£

- PROJECT_ROOT ͬʱÂú×ã Bash ¾ø¶Ô·¾¶УÑéºÍ Python/Windows Îļþ·ÃÎʡ£

- config_schema ¶Ô init ²úÎïΪ VALID£¬allowed_paths ±£³Ö list[str]¡£

- freely-package ÔÚ Windows Git Bash ÏÂÕýȷ¼¤» PATH ÖеÄ freely£¬ÇÒ install-state-check Ϊ ok¡£

- ȱÉÙ PyYAML ʱ doctor/init ¸ø³ö¿ÉִÐеÄÒÀÀµÐ޸´ָÒý£»ÒÀÀµÆëȫʱ feedback ¿ɴ´½¨ raw issue¡£

- ÏÖÓÐ macOS/Linux ³õʼ»¯¡¢ÅäÖúʹò°ü²âÊÔȫ²¿ͨ¹ý¡£
