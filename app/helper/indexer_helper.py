import os.path
import pickle

from app.utils import StringUtils, ExceptionUtils
from app.utils.commons import singleton
from config import Config


# sites.dat 是历史打包文件，新增站点在此以可审查的文本配置进行补充。
BUILTIN_INDEXER_EXTENSIONS = [
    {
        "id": "bt4g",
        "name": "BT4G",
        "domain": "https://bt4gprx.com/",
        "search": {
            "paths": [
                {
                    "path": "search?q={keyword}",
                    "method": "get"
                }
            ]
        },
        "torrents": {
            "list": {
                "selector": "div.notion-list > div.notion-list-item"
            },
            "fields": {
                "title": {
                    "selector": "div.notion-list-item-title > a",
                    "attribute": "title"
                },
                "details": {
                    "selector": "div.notion-list-item-title > a",
                    "attribute": "href"
                },
                "download": {
                    "detail": {
                        "hash": "//a[contains(@href, 'downloadtorrentfile.com/hash/')]/@href"
                    }
                },
                "size": {
                    "selector": "div.notion-list-item-meta b.cpill"
                },
                "seeders": {
                    "selector": "span.notion-seeders"
                },
                "leechers": {
                    "selector": "span.notion-leechers"
                },
                "downloadvolumefactor": {
                    "case": {
                        "*": 0
                    }
                },
                "uploadvolumefactor": {
                    "case": {
                        "*": 1
                    }
                }
            }
        }
    }
]


@singleton
class IndexerHelper:
    _indexers = []

    def __init__(self):
        self.init_config()

    def init_config(self):
        try:
            with open(os.path.join(Config().get_inner_config_path(),
                                   "sites.dat"),
                      "rb") as f:
                self._indexers = pickle.load(f)
            loaded_ids = {indexer.get("id") for indexer in self._indexers}
            self._indexers.extend(indexer for indexer in BUILTIN_INDEXER_EXTENSIONS
                                  if indexer.get("id") not in loaded_ids)
        except Exception as err:
            ExceptionUtils.exception_traceback(err)

    def get_all_indexers(self):
        return self._indexers

    def get_indexer(self,
                    url,
                    cookie=None,
                    name=None,
                    rule=None,
                    public=None,
                    proxy=False,
                    parser=None,
                    ua=None,
                    render=None,
                    language=None,
                    pri=None):
        if not url:
            return None
        for indexer in self._indexers:
            if not indexer.get("domain"):
                continue
            if StringUtils.url_equal(indexer.get("domain"), url):
                return IndexerConf(datas=indexer,
                                   cookie=cookie,
                                   name=name,
                                   rule=rule,
                                   public=public,
                                   proxy=proxy,
                                   parser=parser,
                                   ua=ua,
                                   render=render,
                                   builtin=True,
                                   language=language,
                                   pri=pri)
        return None


class IndexerConf(object):

    def __init__(self,
                 datas=None,
                 cookie=None,
                 name=None,
                 rule=None,
                 public=None,
                 proxy=False,
                 parser=None,
                 ua=None,
                 render=None,
                 builtin=True,
                 language=None,
                 pri=None):
        if not datas:
            return
        # ID
        self.id = datas.get('id')
        # 名称
        self.name = datas.get('name') if not name else name
        # 是否内置站点
        self.builtin = builtin
        # 域名
        self.domain = datas.get('domain')
        # 搜索
        self.search = datas.get('search', {})
        # 批量搜索，如果为空对象则表示不支持批量搜索
        self.batch = self.search.get("batch", {}) if builtin else {}
        # 解析器
        self.parser = parser if parser is not None else datas.get('parser')
        # 是否启用渲染
        self.render = render if render is not None else datas.get("render")
        # 浏览
        self.browse = datas.get('browse', {})
        # 种子过滤
        self.torrents = datas.get('torrents', {})
        # 分类
        self.category = datas.get('category', {})
        # Cookie
        self.cookie = cookie
        # User-Agent
        self.ua = ua
        # 过滤规则
        self.rule = rule
        # 是否公开站点
        self.public = public
        # 是否使用代理
        self.proxy = proxy
        # 仅支持的特定语种
        self.language = language
        # 索引器优先级
        self.pri = pri if pri else 0
