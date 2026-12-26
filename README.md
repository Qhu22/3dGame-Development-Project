# 3dGame-Development-Project

Unity로 만드는 3D 게임 프로젝트입니다.

## 폴더 구조

| 경로 | 내용 |
|---|---|
| `Game/` | Unity 프로젝트 (Unity Hub에서 생성) |
| `ArtSource/` | Blender 원본 파일(`.blend`) |

## 개발 환경 설정

아래 작업은 모두 Unity와 Blender를 쓸 본인 PC에서 합니다.

### 1. 프로그램 설치

- Unity Hub와 Unity 6 LTS
- Blender
- Git, [Git LFS](https://git-lfs.com) (설치 후 `git lfs install` 한 번 실행)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (MCP 서버 실행용)
- Claude Code

### 2. Unity 프로젝트 생성

Unity Hub → New project → **Universal 3D** 템플릿

- Project name: `Game`
- Location: 이 저장소를 클론한 폴더

### 3. Unity MCP 연결 ([문서](https://github.com/CoplayDev/unity-mcp))

1. Unity에서 Package Manager → `+` → Add package from git URL:
   `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main`
2. `Window → MCP for Unity → Configure All Detected Clients`

### 4. Blender MCP 연결 ([문서](https://github.com/ahujasid/mcp-for-blender))

```bash
uvx mcp-for-blender setup
```

### 5. 연결 확인

Unity와 Blender를 켠 상태에서 Claude Code를 다시 시작하고 요청해 봅니다.

- "Unity 원점에 큐브를 만들고 Rigidbody를 추가해줘"
- "Blender에서 로우폴리 나무를 만들어줘"

Blender MCP는 AI가 작성한 코드를 Blender에서 실행합니다. 작업 전에 파일을 저장하세요.
