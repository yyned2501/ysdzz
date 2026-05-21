# 控制流程集成计划 (Integration Plan for ctrl.py)

本计划旨在将 `ctrl.py` 中的核心控制逻辑精华集成到当前项目的架构中，以增强系统的灵活性、自动化程度和健壮性。

## 1. 核心改进点

### 1.1 自动页面注册 (Auto Registration)
- **目标**: 减少 `main.py` 或 `build_runtime` 中的手动注册代码。
- **实现**: 在 `PageRegistry` 中增加 `register_module(module, is_other=False)` 方法，利用 `inspect` 自动扫描并注册 `BasePage` 子类。
- **状态**: 已完成。

### 1.2 多预期页面支持 (Multi-Expected Pages)
- **目标**: 支持从一个页面跳转到多个可能的后续页面（分支跳转）。
- **实现**: 将 `RuntimeState.expected_page_name` 更改为 `expected_pages: list[str]`。
- **状态**: 已完成。

### 1.3 目标驱动动作分发 (Aim-Driven Actions)
- **目标**: 允许同一个页面根据当前任务目标（Aim）执行不同的动作。
- **实现**: 
    - 在 `RuntimeState` 中增加 `aim: str | None`。
    - 在 `BasePage` 中增加分发逻辑，优先尝试调用与 `aim` 同名的方法。
- **状态**: 已完成。

### 1.4 “其他页面”匹配机制 (Match Other/Popups)
- **目标**: 专门处理弹窗、断线重连等非主流程页面。
- **实现**: 
    - `PageRegistry` 维护 `_other_pages` 列表。
    - `StateMachine` 在主页面匹配失败后，自动尝试匹配“其他页面”。
- **状态**: 已完成框架接入，待补充具体弹窗页面。

### 1.5 错误计数与自动恢复 (Error Recovery)
- **目标**: 防止脚本卡死，具备自我修复能力。
- **实现**: 
    - 增加 `error_count` 计数。
    - 连续匹配失败达到阈值时，执行：截图存证 -> 重连设备 -> 重置状态。
- **状态**: 已完成。

## 2. 详细设计

### 2.1 控制流图 (Control Flow)

```mermaid
flowchart TD
    Start[循环开始] --> Screenshot[单次截图]
    Screenshot --> CheckExpected{有预期页面列表?}
    
    CheckExpected -- 是 --> MatchExpected[按顺序匹配预期页面]
    MatchExpected -- 命中 --> ExecuteAction[执行 page.action]
    MatchExpected -- 未命中 --> CheckTimeout{是否超时?}
    CheckTimeout -- 否 --> EndRound[结束本轮]
    CheckTimeout -- 是 --> ClearExpected[清空预期页面]
    ClearExpected --> GlobalMatch
    
    CheckExpected -- 否 --> GlobalMatch[全局匹配主页面]
    GlobalMatch -- 命中 --> ExecuteAction
    GlobalMatch -- 未命中 --> MatchOther[匹配“其他页面”/弹窗]
    
    MatchOther -- 命中 --> ExecuteOther[执行其他页面动作]
    MatchOther -- 未命中 --> IncError[累加错误计数]
    
    ExecuteAction --> ResetError[重置错误计数]
    ExecuteOther --> ResetError
    
    ResetError --> UpdateState[更新预期页面与 Aim]
    UpdateState --> EndRound
    
    IncError --> CheckMaxError{错误 > 阈值?}
    CheckMaxError -- 是 --> Recovery[截图 + 重连设备]
    CheckMaxError -- 否 --> EndRound
```

### 2.2 模块变更清单

| 模块 | 变更内容 |
| :--- | :--- |
| `app/runtime/registry.py` | 增加 `register_module`, `_other_pages` 支持 |
| `app/runtime/state.py` | 增加 `expected_pages`, `aim`, `error_count` |
| `app/runtime/loop.py` | 实现双轨匹配、错误恢复逻辑、Aim 分发支持 |
| `app/pages/base.py` | 增加 `action` 的默认分发逻辑 |
| `app/runtime/__init__.py` | 更新 `build_runtime` 使用自动注册 |

## 3. 实施步骤

1. **[x]** 修改 `app/runtime/registry.py`：实现 `register_module`。
2. **[x]** 修改 `app/runtime/state.py`：扩展状态字段。
3. **[x]** 修改 `app/pages/base.py`：支持 `aim` 分发。
4. **[x]** 修改 `app/runtime/loop.py`：重构 `run_once` 核心逻辑。
5. **[x]** 修改 `app/runtime/__init__.py`：更新装配逻辑。
6. **[ ]** 验证：确保现有 `LobbyPage` 和 `GamePage` 仍能正常工作。
