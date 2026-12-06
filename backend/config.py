import logging
import pprint
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import yaml


class ConfigArg(SimpleNamespace):
    """
    参数类
    """

    def to_dict(self) -> dict[str, Any]:
        """
        将参数对象递归地转为字典
        :return: 参数字典
        """
        return {
            key: value.to_dict() if isinstance(value, ConfigArg) else value
            for key, value in vars(self).items()
        }


class Config:
    """
    配置类
    """
    # 保存全部参数
    args = ConfigArg()

    @classmethod
    def read_cfg(cls, cfg_path: Path):
        """
        读取YAML格式的配置文件，返回字典
        :param cfg_path: 配置文件路径
        :return: 参数字典
        """
        with open(cfg_path, 'r', encoding='utf-8') as file:
            cfg = yaml.safe_load(file)
        cls.update_args(cfg)

    @classmethod
    def update_args(cls, new_args: dict | list[dict]):
        """
        更新 Config.args
        :param new_args: 参数字典
        """

        def _recursive_update(arg: ConfigArg, updates: dict):
            """
            递归更新
            :param arg: 待更新的参数对象
            :param updates: 参数字典
            """
            for key, value in updates.items():
                if isinstance(value, dict):
                    current_attr = getattr(arg, key, ConfigArg())
                    _recursive_update(current_attr, value)
                    setattr(arg, key, current_attr)
                else:
                    setattr(arg, key, value)

        if isinstance(new_args, dict):
            new_args = [new_args]
        for arg_dict in new_args:
            _recursive_update(cls.args, arg_dict)

    @classmethod
    def logging_args(cls):
        """
        整齐打印 Config.args 为日志
        """
        # 将 Path 对象转为字符串，避免打印多余内容
        args_str = pprint.pformat({key: str(value) if isinstance(value, Path) else value
                                   for key, value in cls.args.to_dict().items()})
        logging.info(args_str)


Config.read_cfg(Path(__file__).parent / "config.yaml")
