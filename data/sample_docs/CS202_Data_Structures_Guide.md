# CS202 - Data Structures and Algorithms
## Comprehensive Study Guide

### Chapter 1: Arrays and Linked Lists

**Arrays**
An array is a contiguous block of memory storing elements of the same type. Arrays provide O(1) random access using an index. Insertion and deletion at arbitrary positions are O(n) due to shifting.

Properties:
- Fixed size (in most languages)
- Cache-friendly due to contiguous memory layout
- Direct indexing: arr[i] accesses element in O(1)
- Dynamic arrays (e.g., Python lists, Java ArrayList) resize automatically

**Linked Lists**
A linked list is a linear data structure where elements (nodes) are stored in non-contiguous memory, connected via pointers.

Types:
- Singly Linked List: each node points to next
- Doubly Linked List: each node points to next and previous
- Circular Linked List: last node points back to head

Operations:
- Insertion at head: O(1)
- Insertion at tail: O(n) for singly, O(1) for doubly with tail pointer
- Search: O(n)
- Deletion: O(n) to find, O(1) to remove

### Chapter 2: Stacks and Queues

**Stacks**
A stack is a Last-In-First-Out (LIFO) data structure.
- push(x): add element to top — O(1)
- pop(): remove from top — O(1)
- peek(): view top without removing — O(1)

Applications: function call stack, undo operations, expression evaluation, DFS traversal.

**Queues**
A queue is a First-In-First-Out (FIFO) data structure.
- enqueue(x): add to rear — O(1)
- dequeue(): remove from front — O(1)

Variants: Double-ended queue (Deque), Priority Queue, Circular Queue.
Applications: BFS traversal, task scheduling, print spooling.

### Chapter 3: Trees

**Binary Trees**
A binary tree is a hierarchical structure where each node has at most two children (left and right).

Key terms:
- Root: topmost node
- Leaf: node with no children
- Height: longest path from root to leaf
- Depth: distance from root to a node

**Binary Search Trees (BST)**
A BST maintains the property: left subtree values < node value < right subtree values.
- Search: O(h) where h is height; O(log n) average, O(n) worst case
- Insertion: O(h)
- Deletion: O(h)

**Balanced BSTs**
AVL Trees: self-balancing BST where heights of left and right subtrees differ by at most 1. Guarantees O(log n) for all operations.

Red-Black Trees: used in Java TreeMap, Linux kernel. Maintains balance through color properties. O(log n) guaranteed.

**Heaps**
A heap is a complete binary tree satisfying the heap property:
- Max-heap: parent ≥ children
- Min-heap: parent ≤ children

Used in: Priority Queue implementation, Heapsort, Dijkstra's algorithm.
Build heap: O(n). Insert: O(log n). Extract-max/min: O(log n).

### Chapter 4: Sorting Algorithms

| Algorithm | Best | Average | Worst | Space | Stable |
|-----------|------|---------|-------|-------|--------|
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) | Yes |
| Selection Sort | O(n²) | O(n²) | O(n²) | O(1) | No |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) | Yes |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Yes |
| Quick Sort | O(n log n) | O(n log n) | O(n²) | O(log n) | No |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) | No |
| Counting Sort | O(n+k) | O(n+k) | O(n+k) | O(k) | Yes |

**Merge Sort** divides the array recursively then merges sorted halves. Always O(n log n) but requires O(n) extra space.

**Quick Sort** picks a pivot and partitions. Average O(n log n) but O(n²) worst case. In practice, fastest due to cache efficiency.

### Chapter 5: Graph Algorithms

**Graph Representations:**
- Adjacency Matrix: O(V²) space, O(1) edge lookup
- Adjacency List: O(V+E) space, O(degree) edge lookup

**Breadth-First Search (BFS)**
Uses a queue. Explores level by level. Time: O(V+E). Used for: shortest path in unweighted graphs, level-order traversal.

**Depth-First Search (DFS)**
Uses a stack (or recursion). Time: O(V+E). Used for: cycle detection, topological sort, connected components.

**Dijkstra's Algorithm**
Finds shortest path from source to all vertices in weighted graphs (non-negative weights). Uses a min-priority queue. Time: O((V+E) log V).

**Bellman-Ford Algorithm**
Handles negative weights. Time: O(VE). Detects negative cycles.

### Exam Schedule

- Quiz 1 (Arrays & Linked Lists): Week 3, Friday
- Quiz 2 (Trees & Heaps): Week 6, Friday  
- Midterm (Chapters 1-4): Week 8
- Final Exam (All topics): Week 16, comprehensive

**Office Hours**: Tuesday and Thursday 2-4 PM, Room CS-204

### Programming Assignments

Assignment 2: Implement a generic BST with insert, delete, search, and in-order traversal. Submit via course portal. Due Week 5.

Assignment 3: Graph traversal — implement BFS and DFS for an adjacency list representation. Include cycle detection. Due Week 9.
