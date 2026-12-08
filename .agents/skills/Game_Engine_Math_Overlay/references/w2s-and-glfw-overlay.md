# W2S Transformation & GLFW External Overlay Snippets (Track A)

> Nạp on-demand từ [`../SKILL.md`](../SKILL.md) khi cần code mẫu World-to-Screen hoặc cửa sổ overlay trong suốt GLFW + OpenGL3 + ImGui.

## 1. World-to-Screen (Row-Major C++ Template)

```cpp
struct Vector3 { float x, y, z; };
struct Vector2 { float x, y; };
struct Matrix4x4 { float m[4][4]; };

// Note: OpenGL/Unity Matrix4x4 is typically Column-Major; transpose indexing if boxes invert.
bool WorldToScreen(Vector3 pos, Vector2& screen, const Matrix4x4& mat, int w, int h) {
    float clipX = pos.x * mat.m[0][0] + pos.y * mat.m[0][1] + pos.z * mat.m[0][2] + mat.m[0][3];
    float clipY = pos.x * mat.m[1][0] + pos.y * mat.m[1][1] + pos.z * mat.m[1][2] + mat.m[1][3];
    float clipW = pos.x * mat.m[3][0] + pos.y * mat.m[3][1] + pos.z * mat.m[3][2] + mat.m[3][3];
    if (clipW < 0.1f) return false;
    float ndcX = clipX / clipW;
    float ndcY = clipY / clipW;
    screen.x = (w * 0.5f) + (ndcX * w * 0.5f);
    screen.y = (h * 0.5f) - (ndcY * h * 0.5f);
    return true;
}
```

## 2. Transparent Click-Through Window (GLFW + Win32)

```cpp
#include <GLFW/glfw3.h>
#define GLFW_EXPOSE_NATIVE_WIN32
#include <GLFW/glfw3native.h>

void SetupTransparentWindow(GLFWwindow* window) {
    HWND hwnd = glfwGetWin32Window(window);
    SetWindowLongPtr(hwnd, GWL_EXSTYLE, WS_EX_TOPMOST | WS_EX_TRANSPARENT | WS_EX_LAYERED);
    SetLayeredWindowAttributes(hwnd, RGB(0, 0, 0), 0, LWA_COLORKEY);
    glfwSwapInterval(1); // Mandatory VSync
}
```

> **Render Loop Discipline:** Khi `GetForegroundWindow() != targetHwnd`, bỏ qua vẽ frame và `Sleep(50–100ms)`. Dùng double-buffered snapshot từ Fast Poller thread, không gọi `RPM` bên trong vòng lặp render.
