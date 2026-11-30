---
name: Game Engine Architecture & Overlay Mathematics
description: Track A (External) architecture — External Performance Guardrails (Batch-Read RPM, Decoupled Threading & VSync), Unity/UE lifecycles, Row/Column-Major W2S math, and GLFW transparent click-through overlay.
---

# GAME ENGINE ARCHITECTURE & OVERLAY MATHEMATICS (EXTERNAL)

This skill covers performance-safe external memory polling, spatial transformations, native game loops, and independent overlay rendering techniques from out-of-process.

> **Track Coverage**: This skill covers **Track A (External)** overlay only.
> For **Track B (Internal)** DirectX SwapChain hook overlay, see [`Code_Injection_Internal_Modding/SKILL.md`](../Code_Injection_Internal_Modding/SKILL.md).
> For AC stealth caveats on `WDA_EXCLUDEFROMCAPTURE` & overlays, see [`AC_Bypass_Strategy/SKILL.md`](../AC_Bypass_Strategy/SKILL.md).

---

## 0. External Performance Guardrails (MANDATORY)

Poorly paced external trainers cause micro-stutters and high CPU usage. Enforce these 3 rules:
1. **Batch-Read Structs (1 Syscall Instead of 40)**: Never call `ReadProcessMemory` per field inside an entity loop. Read a contiguous `256–1024 byte` block in **one** `RPM` call into a stack buffer and parse fields locally.
   ```cpp
   alignas(16) uint8_t raw[0x200];
   if (SafeReadBlock(hProc, entityPtr, raw, sizeof(raw))) {
       float hp = *reinterpret_cast<float*>(raw + OFF_HEALTH);
       Vector3 pos = *reinterpret_cast<Vector3*>(raw + OFF_POS);
   }
   ```
2. **Decoupled Threads & Sleep Discipline**: Never spin-loop at 100% CPU. Separate **Slow State Poller** (`5–15 Hz`, `sleep_for(100ms)` for entity discovery/inventory/stats) from **Fast ESP Poller** (`60–120 Hz` for ViewMatrix & active positions), sharing a double-buffered snapshot with the Render Thread.
3. **Foreground-Only Rendering & VSync**: Enable VSync (`glfwSwapInterval(1)`) and sleep `50–100ms` skipping frame rendering whenever the target game window is minimized or unfocused (`GetForegroundWindow()`).

> **W2S Matrix Trap (Row-Major vs Column-Major)**: DirectX/UE matrices are commonly **Row-Major**, while OpenGL/Unity `Matrix4x4` are commonly **Column-Major**. If ESP boxes move inversely or stretch off-screen, transpose the 4×4 indexing (`m[col][row]` vs `m[row][col]`) during Phase-0 Live Probe verification.

---

## 1. Game Loop & Lifecycle Execution

Understanding engine lifecycles is critical for knowing when variables (like player coordinates) update in RAM.

### Unity (C# / MonoBehaviour) Lifecycle:
```
Awake() ──► Start() ──► FixedUpdate() (Physics) ──► Update() (Logic) ──► LateUpdate() (Camera)
```
- **LateUpdate Crossover:** Perfect for camera matrix extraction, as camera position updates here after player movement.

### Unreal Engine (C++ / AActor) Lifecycle:
```
PostActorCreated() ──► BeginPlay() ──► Tick(float DeltaSeconds) ──► EndPlay()
```

### Entity Component System (ECS) vs Object-Oriented (OOP):
- **OOP (Traditional):** Data is contiguous per object (e.g. `PlayerObject -> [Health, Position, Team]`).
- **ECS (Modern):** Components are isolated in large arrays by type (e.g. `PositionArray` stores positions for all Entities in contiguous memory).

---

## 2. World-to-Screen (W2S) Transformation

To draw a 2D bounding box around an entity in a 3D environment, the entity's 3D coordinates must be multiplied by the camera's **View Matrix** read dynamically from the game's memory.

### W2S Algorithm (C++):
```cpp
struct Vector3 { float x, y, z; };
struct Vector2 { float x, y; };
struct Matrix4x4 { float m[4][4]; };

bool WorldToScreen(Vector3 pos, Vector2& screen, Matrix4x4 matrix, int screenWidth, int screenHeight) {
    float clipX = pos.x * matrix.m[0][0] + pos.y * matrix.m[0][1] + pos.z * matrix.m[0][2] + matrix.m[0][3];
    float clipY = pos.x * matrix.m[1][0] + pos.y * matrix.m[1][1] + pos.z * matrix.m[1][2] + matrix.m[1][3];
    float clipZ = pos.x * matrix.m[2][0] + pos.y * matrix.m[2][1] + pos.z * matrix.m[2][2] + matrix.m[2][3];
    float clipW = pos.x * matrix.m[3][0] + pos.y * matrix.m[3][1] + pos.z * matrix.m[3][2] + matrix.m[3][3];

    // Clipping check: if object is behind camera, discard
    if (clipW < 0.1f) return false;

    // Perspective division
    Vector3 ndc = { clipX / clipW, clipY / clipW, clipZ / clipW };

    // Convert NDC to screen pixel coordinates
    screen.x = (screenWidth / 2.0f) + (ndc.x * screenWidth / 2.0f);
    screen.y = (screenHeight / 2.0f) - (ndc.y * screenHeight / 2.0f);
    return true;
}
```

---

## 3. External Overlay Window using GLFW & OpenGL3 (C++)

To render without injecting drawing hooks, establish a transparent borderless click-through window.

### Setup Transparent Window:
```cpp
#include <GLFW/glfw3.h>
#define GLFW_EXPOSE_NATIVE_WIN32
#include <GLFW/glfw3native.h>

void SetupTransparentWindow(GLFWwindow* window) {
    HWND hwnd = glfwGetWin32Window(window);
    // Transparent, layered, topmost, click-through styles
    SetWindowLongPtr(hwnd, GWL_EXSTYLE, WS_EX_TOPMOST | WS_EX_TRANSPARENT | WS_EX_LAYERED);
    SetLayeredWindowAttributes(hwnd, RGB(0, 0, 0), 0, LWA_COLORKEY);
    // Hide window from screenshots / game capture tools
    SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE);
}
```

### Rendering Loop:
```cpp
void RenderLoop(GLFWwindow* window) {
    while (!glfwWindowShouldClose(window)) {
        glfwPollEvents();
        glClearColor(0.0f, 0.0f, 0.0f, 0.0f); // Clear to black (makes transparent)
        glClear(GL_COLOR_BUFFER_BIT);

        ImGui_ImplOpenGL3_NewFrame();
        ImGui_ImplGlfw_NewFrame();
        ImGui::NewFrame();

        // Draw external ESP overlay
        ImDrawList* drawList = ImGui::GetBackgroundDrawList();
        drawList->AddRect(ImVec2(100, 100), ImVec2(200, 200), IM_COL32(0, 255, 0, 255), 0.0f, 0, 2.0f);

        ImGui::Render();
        ImGui_ImplOpenGL3_RenderDrawData(ImGui::GetDrawData());
        glfwSwapBuffers(window);
    }
}
```
