# 游戏自动化脚本架构草案

## 1. 目标

本项目用于构建基于 `imouse-py` 的高频循环游戏自动化脚本框架。

核心约束：

- 单次 `action` 执行期间只能截图一次
- 禁止长时间阻塞式 `sleep`
- 页面逻辑与设备能力解耦
- 状态缓存集中管理
- 旧项目 `old/` 仅作为参考来源，不直接继承目录结构

---

## 2. 推荐目录结构

```text
.
├─ ARCHITECTURE.md
├─ main.py
├─ requirements.txt
└─ app/
   ├─ __init__.py
   ├─ config/
   │  ├─ __init__.py
   │  ├─ regions.py
   │  ├─ colors.py
   │  └─ settings.py
   ├─ core/
   │  ├─ __init__.py
   │  ├─ device.py
   │  ├─ screenshot.py
   │  ├─ mouse.py
   │  └─ vision.py
   ├─ runtime/
   │  ├─ __init__.py
   │  ├─ context.py
   │  ├─ state.py
   │  ├─ loop.py
   │  └─ registry.py
   ├─ pages/
   │  ├─ __init__.py
   │  ├─ base.py
   │  └─ game.py
   └─ utils/
      ├─ __init__.py
      └─ mathx.py
```

---

## 3. 模块职责

### 3.1 入口层

- `main.py`
  - 创建运行时对象
  - 初始化设备适配器
  - 装配页面注册表
  - 启动高频循环

### 3.2 配置层

- `app/config/colors.py`
  - 页面识别点色
  - 技能点色
  - 武器点色
  - 敌人点色

- `app/config/regions.py`
  - 游戏检测区域
  - 武器识别区域
  - 敌人识别区域

- `app/config/settings.py`
  - 相似度
  - 瞄准阈值
  - 扫射边界
  - 扫射步长
  - 拖拽步数

### 3.3 核心能力层

- `app/core/device.py`
  - 封装 `imouse-py` 设备初始化
  - 提供统一设备访问入口

- `app/core/screenshot.py`
  - 提供截图能力
  - 返回标准图像对象
  - 提供离线图像加载与保存能力，用于识别调试与素材复用

- `app/core/mouse.py`
  - 封装点击、按下、抬起、移动、拖拽
  - 保证业务层不直接调用底层 API

- `app/core/vision.py`
  - 封装点色判断与多色查找
  - 支持基于已有截图做重复识别
  - 支持离线模板素材加载与内存缓存，减少重复文件 IO

### 3.4 运行时层

- `app/runtime/context.py`
  - 定义单次循环上下文对象
  - 持有本轮唯一截图
  - 暴露页面动作需要的只读输入

- `app/runtime/state.py`
  - 定义跨轮次缓存状态
  - 包括武器位置、扫射方向、最近页面等

- `app/runtime/loop.py`
  - 高层循环调度
  - 每轮构建上下文
  - 维护预期页面优先匹配与超时降级机制
  - 选择命中页面并执行 `action`

- `app/runtime/registry.py`
  - 页面注册与遍历
  - 类似 Web 路由表维护 `blueprint -> page_name -> page_class` 映射
  - 支持一级注册表加二级蓝图分类
  - 提供按蓝图与名称解析页面类以及按顺序遍历页面的能力
  - 维护页面优先级

### 3.5 页面层

- `app/pages/base.py`
  - 页面基类
  - 定义 `match` 与 `action` 接口
  - `action` 默认返回 `None`，跳转时可返回预期页面名字符串

- `app/pages/game.py`
  - 游戏内页面逻辑
  - 实现技能释放、敌人瞄准、无敌人扫射
  - 只能依赖运行时上下文和核心封装

### 3.6 工具层

- `app/utils/mathx.py`
  - 坐标钳制
  - 距离判断
  - 步进拆分
  - 目标插值

---

## 4. 关键对象设计

### 4.1 运行时上下文

建议定义：

- `GameActionContext`
  - `frame`
  - `vision`
  - `mouse`
  - `state`
  - `settings`

用途：

- 保证页面逻辑只依赖上下文，不直接访问全局变量
- 保证一次 `action` 内只使用同一张截图

### 4.2 状态缓存

建议拆分为：

- `WeaponState`
  - `point`
  - `last_seen_at`

- `ScanState`
  - `direction`
  - `step`
  - `min_x`
  - `max_x`

- `RuntimeState`
  - `weapon`
  - `scan`
  - `current_page`
  - `expected_page_name`
  - `expected_start_time`

说明：

- `weapon.point` 用于缓存大炮位置，避免每轮高频找色
- `scan.direction` 用于无敌人时左右摆动
- `scan.step` 为固定步长，不允许一次横跨全屏
- `expected_page_name` 用于记录动作触发后期待优先命中的页面
- `expected_start_time` 用于控制等待窗口，超时后自动恢复全局扫描

---

## 5. 高频执行链

```mermaid
flowchart TD
    A[main.py] --> B[runtime.loop]
    B --> C[构建 GameActionContext]
    C --> D[截图一次]
    D --> E{存在 expected_page_name}
    E -->|是| F[仅匹配预期页面]
    F --> G{是否超时}
    G -->|否 且命中| H[执行 page.action]
    G -->|否 且未命中| I[结束本轮等待下一帧]
    G -->|是| J[清空 expected_page_name]
    E -->|否| K[遍历 pages]
    J --> K
    K --> L[page.match]
    L --> M[命中页面]
    M --> N[执行 page.action]
    N --> O[读取返回值并设置 expected_page_name]
```

执行原则：

1. 每轮循环先截图一次
2. 所有识别都基于该截图
3. 存在预期页面时，优先走局部匹配轨道
4. 预期页面未就绪但未超时时，不进入全局扫描
5. 页面 `action` 快速返回
6. 不在页面逻辑中加入大阻塞等待
7. 离线图像加载、模板缓存仅用于调试、素材复用与减少重复 IO，不得破坏单次 `action` 单截图原则

---

## 6. 游戏页面动作拓扑

```mermaid
flowchart TD
    A[game.match] --> B[在游戏中]
    B --> C[game.action]
    C --> D[技能可用则立即点击]
    C --> E[检测武器缓存]
    E --> F[无缓存则找武器]
    C --> G[检测敌人]
    G --> H[有敌人]
    G --> I[无敌人]
    H --> J[选择最下方敌人]
    J --> K[比较 weapon x 与 enemy x]
    K --> L[误差小于阈值 快速喷火]
    K --> M[误差较大 少步拖拽瞄准]
    I --> N[按 scan.direction 步进扫射]
    N --> O[触边后反转方向]
```

---

## 7. 预期页面优先匹配与超时降级机制

### 7.1 设计目标

当某个页面执行了会引发跳转的动作后，调度中心不应立刻恢复全局扫描，而应优先等待它最可能进入的下一个页面。

这样做有三个好处：

- 减少跳转中间态对全局匹配的干扰
- 提高高频轮询下的目标页面捕捉速度
- 为页面跳转链提供可控的超时降级机制

### 7.2 页面动作返回值规范

[`BasePage.action()`](app/pages/base.py:1) 统一约定：

- 默认返回 `None`
- 如果动作会触发页面切换，则返回预期页面名字符串
- 推荐返回页面名字符串，而不是直接返回页面类，以避免页面之间形成循环导入

示例：

- `LobbyPage.action()` 点击开始战斗后返回 `"GamePage"`
- `RewardPage.action()` 点击确认后返回 `"LobbyPage"`

### 7.3 StateMachine 运行时字段

建议在 [`StateMachine`](app/runtime/loop.py) 中维护：

- `expected_page = None`
- `expected_start_time = 0.0`
- `TIMEOUT = 5.0`

其中：

- `expected_page` 建议存储解析后的页面类
- 页面层只返回字符串页面名
- 注册表负责将字符串页面名解析成页面类，避免页面之间直接引用

### 7.4 主循环双轨逻辑

1. 先截图一次
2. 如果存在 `expected_page`
   - 未超时时，只匹配 `expected_page`
   - 命中则执行该页面动作并清空 `expected_page`
   - 未命中则直接结束本轮，等待下一次循环
3. 如果超时，则清空 `expected_page` 并恢复全局扫描
4. 当 `expected_page` 为空时，执行常规全局页面遍历
5. 页面 `action` 若返回页面名字符串，则通过注册表解析并写回 `expected_page`

### 7.5 循环导入规避策略

推荐策略：

- 页面层只返回页面名字符串
- [`PageRegistry`](app/runtime/registry.py:1) 维护 `name -> page_class` 映射
- [`StateMachine`](app/runtime/loop.py:1) 通过注册表解析字符串，不在页面层直接引用目标页面类

不推荐：

- 在 `LobbyPage` 顶层直接 `import GamePage`
- 在多个页面文件中互相引用页面类

### 7.6 页面注册机制 类似 Web 路由

推荐把页面注册机制设计成类似 Web 路由表。

核心思想：

- 每个页面类声明一个稳定唯一的 `page_name`
- 每个页面类还声明所属 `blueprint`
- `blueprint` 不再是独立业务对象，而是由 [`app/pages/`](app/pages/) 下的二级目录承载
- 所有页面在启动阶段统一注册到 [`PageRegistry`](app/runtime/registry.py:1)
- 调度中心只依赖注册表，不直接硬编码页面类列表
- 预期页面跳转通过 `blueprint.page_name` 完成解析，避免循环导入

### 7.7 二级目录即蓝图机制

页面目录结构建议采用二级目录分类，并约定“一个二级目录就是一个蓝图”。

用途：

- 将页面按功能模块归档，例如大厅、战斗、结算、弹窗
- 让物理目录结构与注册表蓝图保持一致
- 降低大型项目页面数量上来后的管理成本
- 为后续局部扫描、模块禁用、模块级调试提供基础

推荐目录示例：

- [`app/pages/home/`](app/pages/home/)
- [`app/pages/battle/`](app/pages/battle/)
- [`app/pages/reward/`](app/pages/reward/)
- [`app/pages/popup/`](app/pages/popup/)

推荐映射结构：

- `blueprint_name -> ordered pages`
- `blueprint_name.page_name -> page_class`

示例：

- `home.lobby`
- `battle.game`
- `battle.pause`
- `reward.settlement`
- `popup.confirm`

推荐页面声明字段：

- `blueprint = "battle"`
- `page_name = "game"`

推荐约束：

- 页面文件必须放入与 `blueprint` 同名的二级目录中
- 例如 [`GamePage`](app/pages/game.py:1) 后续应迁入 [`app/pages/battle/game.py`](app/pages/battle/game.py)
- 例如 [`LobbyPage`](app/pages/lobby.py:1) 后续应迁入 [`app/pages/home/lobby.py`](app/pages/home/lobby.py)

推荐注册接口：

- [`PageRegistry.register()`](app/runtime/registry.py:1)
- [`PageRegistry.resolve()`](app/runtime/registry.py:1)
- [`PageRegistry.iter_pages()`](app/runtime/registry.py:1)
- [`PageRegistry.iter_blueprint()`](app/runtime/registry.py:1)

推荐解析规则：

1. 优先支持完整键，如 `battle.game`
2. 允许在名称全局唯一时支持短名，如 `game`
3. 若短名冲突，则强制使用完整键解析

启动装配建议：

1. 在 [`main.py`](main.py) 中调用 `build_runtime()` 创建运行时对象
2. 在 `build_runtime()` 内部创建 [`PageRegistry`](app/runtime/registry.py:9) 实例
3. 显式注册页面，并保证注册类与目录蓝图一致
4. 将注册表与核心能力注入 [`StateMachine`](app/runtime/loop.py:11)
5. 在 [`main.py`](main.py) 中仅保留 `runtime.start()` 启动语句
6. [`StateMachine.run_forever()`](app/runtime/loop.py:84) 只通过注册表遍历与解析页面

当前落地约束：

- [`main.py`](main.py) 只负责装配运行时与启动
- 页面注册集中在运行时构建阶段完成
- 页面层不直接创建设备、截图、鼠标、识别实例
- 入口层不写业务 `while` 循环，循环职责下沉到 [`app/runtime/loop.py`](app/runtime/loop.py)

这样处理后，页面匹配关系将像路由声明一样集中维护，同时目录结构也天然体现蓝图分类。

---

## 8. 引用拓扑约束

允许的单向依赖：

- `main.py -> app.runtime -> app.pages`
- `main.py -> app.runtime -> app.core`
- `app.runtime -> app.pages`
- `app.pages -> app.runtime`
- `app.pages -> app.core`
- `app.pages -> app.config`
- `app.runtime -> app.core`
- `app.runtime -> app.config`
- `app.core` 不依赖 `app.pages`
- `app.config` 不依赖业务模块
- `app.utils` 只能提供纯工具，不反向依赖页面或运行时

禁止：

- `app/core/*` 引用 `app/pages/*`
- `app/core/*` 引用 `app/runtime/*` 的业务对象
- `app/pages/*` 直接调用底层 `imouse-py`
- `app/pages/*` 重复截图
- 页面模块之间相互循环引用

---

## 9. 旧项目复用策略

可择机参考：

- `old/app/app.py`
  - 参考截图处理
  - 参考找色与点色实现
  - 参考鼠标移动封装

- `old/app/pages/game.py`
  - 参考游戏识别点色
  - 参考技能、武器、敌人颜色模板
  - 参考基础瞄准思路

不直接沿用：

- 旧版页面直接持有过多执行细节
- 阻塞式 `sleep` 逻辑
- 旧的耦合式目录结构

---

## 10. 第一阶段骨架文件建议

第一步只创建骨架，不写完整业务：

- `ARCHITECTURE.md`
- `main.py`
- `app/__init__.py`
- `app/config/__init__.py`
- `app/config/colors.py`
- `app/config/regions.py`
- `app/config/settings.py`
- `app/core/__init__.py`
- `app/core/device.py`
- `app/core/screenshot.py`
- `app/core/mouse.py`
- `app/runtime/__init__.py`
- `app/core/vision.py`
- `app/runtime/__init__.py`
- `app/runtime/context.py`
- `app/runtime/state.py`
- `app/runtime/loop.py`
- `app/runtime/registry.py`
- `app/pages/__init__.py`
- `app/pages/base.py`
- `app/pages/game.py`
- `app/utils/__init__.py`
- `app/utils/mathx.py`

---

## 11. 第二阶段迁移顺序

建议顺序：

1. 先打通运行骨架与依赖导入
2. 再接入设备与截图统一入口
3. 再接入基于单张截图的视觉识别接口
4. 再实现页面匹配与调度
5. 最后把游戏动作逻辑迁入 `app/pages/game.py`

---

## 12. 当前确认结论

当前阶段先做：

- 新项目骨架
- 架构拓扑
- 页面与运行时抽象

当前阶段暂不做：

- 直接改造 `old/`
- 大量搬运旧逻辑
- 完整动作细节实现
