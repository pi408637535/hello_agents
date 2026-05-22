# SemanticMemory 持久化分析

## 链路

```
LLM → MemoryTool → MemoryManager → SemanticMemory → 存储
```

## 存储层分析

`SemanticMemory.add()` 写入三个地方：

| 存储层 | 类型 | 持久化 | 重启后可用 |
|--------|------|--------|-----------|
| Qdrant（向量数据库） | 外部服务 | ✅ | ✅ 向量检索正常 |
| Neo4j（图数据库） | 外部服务 | ✅ | ⚠️ 图检索依赖内存缓存，会降级 |
| `self.semantic_memories` | Python list（内存） | ❌ | ❌ 进程重启后丢失 |

## 关键问题

检索时图搜索路径（`_graph_search`）依赖 `_find_memory_by_id()`，
该方法只查内存中的 `self.semantic_memories`：

```python
# semantic.py:874
def _find_memory_by_id(self, memory_id: str) -> Optional[MemoryItem]:
    for memory in self.semantic_memories:  # 只查内存缓存
        if memory.id == memory_id:
            return memory
    return None
```

进程重启后，Neo4j 里有数据，但内存缓存为空，导致：
- 图搜索能找到 memory_id，但拼不出完整内容，结果为空
- 向量搜索不受影响（Qdrant 结果自带完整 metadata）

## 结论

- 语义记忆**可以持久化**，Qdrant 和 Neo4j 中的数据重启后仍在
- 但进程重启后**图检索路径失效**，只有向量检索路径可正常使用
- 根本原因：内存缓存（`self.semantic_memories`）没有在启动时从数据库重建

---

## Bug：Memory 节点索引定义但从未创建

**位置：** `neo4j_store.py:108` / `semantic.py`

### 现象

`neo4j_store._create_indexes()` 定义了 Memory 节点索引：

```python
"CREATE INDEX memory_id_index IF NOT EXISTS FOR (m:Memory) ON (m.id)"
"CREATE INDEX memory_type_index IF NOT EXISTS FOR (m:Memory) ON (m.memory_type)"
"CREATE INDEX memory_timestamp_index IF NOT EXISTS FOR (m:Memory) ON (m.timestamp)"
```

但整个代码中**没有任何地方创建 Memory 节点**。`memory_id` 只是作为 Entity 节点的属性存储：

```python
# semantic.py
properties = {
    "memory_id": memory_item.id,  # 只是属性，不是节点关系
    ...
}
self.graph_store.add_entity(entity_id=..., properties=properties)
```

### 设计意图 vs 实际实现

| | 设计意图 | 实际实现 |
|--|---------|---------|
| 存储结构 | `(Entity) -[:MENTIONED_IN]-> (Memory)` | `(Entity {memory_id: "xxx"})` |
| Memory 节点 | 应存在 | 从未创建 |
| Memory 索引 | 用于加速查询 | 永远为空，无意义 |

### 实际影响

| 场景 | 向量检索（Qdrant） | 图检索（Neo4j） |
|------|-----------------|----------------|
| 进程运行中 | ✅ 正常 | ✅ 正常（依赖内存缓存）|
| 进程重启后 | ✅ 正常 | ❌ 空结果（内存缓存丢失）|

### 修复方向

在 `semantic.py` 的 `add()` 方法中，补充创建 Memory 节点并建立 Entity → Memory 的关系：

```python
# 待实现：创建 Memory 节点
graph_store.add_memory_node(memory_item)
# 待实现：建立实体到记忆的关系
graph_store.add_relationship(entity_id, memory_item.id, "MENTIONED_IN")
```

同时在进程启动时，从 Neo4j 重建 `self.semantic_memories` 内存缓存。
