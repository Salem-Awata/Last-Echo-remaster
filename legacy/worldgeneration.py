import random
from collections import deque


def generate_world(width=10, height=10, seed=None, wall_chance=0.35,
                   spawn_clear_radius=2, remove_unreachable=True):
    """Generate a wall/floor grid for the Pygame isometric demo.

    Returns a dictionary containing:
    - ``tiles``: mapping of (x, y) to {"color", "wall"}
    - ``walls``: set of wall coordinates
    - ``spawn``: (x, y) spawn coordinate
    - ``seed``: the seed used for generation
    """
    if seed is None:
        seed = random.randrange(0, 2**31)

    rng = random.Random(seed)
    walls = set()

    for y in range(height):
        for x in range(width):
            if rng.random() < wall_chance:
                walls.add((x, y))

    # Keep the border solid so the map cannot be left.
    for x in range(width):
        walls.add((x, 0))
        walls.add((x, height - 1))
    for y in range(height):
        walls.add((0, y))
        walls.add((width - 1, y))

    spawn = (width // 2, height // 2)

    radius = max(0, spawn_clear_radius)
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy > radius * radius:
                continue
            x, y = spawn[0] + dx, spawn[1] + dy
            if 1 <= x < width - 1 and 1 <= y < height - 1:
                walls.discard((x, y))
    walls.discard(spawn)

    if remove_unreachable:
        seen = {spawn}
        queue = deque([spawn])
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))

        while queue:
            x, y = queue.popleft()
            for dx, dy in directions:
                neighbor = (x + dx, y + dy)
                nx, ny = neighbor
                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                if neighbor in seen or neighbor in walls:
                    continue
                seen.add(neighbor)
                queue.append(neighbor)

        for y in range(height):
            for x in range(width):
                if (x, y) not in walls and (x, y) not in seen:
                    walls.add((x, y))

    floor_a = (0, 150, 0)
    floor_b = (0, 100, 150)
    wall_color = (165, 153, 140)
    tiles = {}

    for y in range(height):
        for x in range(width):
            is_wall = (x, y) in walls
            if is_wall:
                color = wall_color
            else:
                color = floor_a if rng.random() < 0.5 else floor_b
            tiles[(x, y)] = {"color": color, "wall": is_wall}

    return {"tiles": tiles, "walls": walls, "spawn": spawn, "seed": seed}


# Unity reference implementation retained below for documentation.
"""
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Tilemaps;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

/// <summary>
/// Procedural isometric map generator (2:1 diamond tiles) with robust colliders.
/// Setup: empty scene (2D project) -> create an empty GameObject -> add this script -> press Play.
/// Everything (grid, tilemaps, sprites, tiles, colliders, test player) is created at runtime.
///
/// Why the colliders stay correct even with pure white noise:
///  1. Wall tiles use ColliderType.Grid  -> collider = exact iso cell diamond (no sprite-shape dependence).
///  2. TilemapCollider2D is merged by a CompositeCollider2D -> no inner seams between neighbouring
///     walls, so nothing can snag on internal edges ("ghost collisions").
///  3. Composite generation is Synchronous -> the collider exists before the first physics step.
///  4. The map border is always solid -> nothing can leave the map.
///  5. Floor cells that cannot be reached from the spawn (4-connectivity, because diagonal diamonds
///     only touch at a single vertex) are turned into walls -> no unreachable or 0-width pockets.
///  6. The spawn area is always cleared.
/// </summary>
public class IsoMapGenerator : MonoBehaviour
{
    public enum NoiseMode { WhiteNoise, Perlin, Cave }

    [Header("Map")]
    [Min(5)] public int width = 40;
    [Min(5)] public int height = 40;
    public int seed = 12345;
    [Tooltip("New random seed on every generation (also when pressing R)")]
    public bool randomSeed = true;

    [Header("Layout")]
    public NoiseMode mode = NoiseMode.WhiteNoise;
    [Range(0f, 1f)] public float wallChance = 0.35f;
    [Tooltip("Perlin mode only: smaller = bigger features")]
    public float perlinScale = 0.12f;
    [Tooltip("Cave mode only: cellular automata passes")]
    [Range(0, 8)] public int caveSmoothing = 4;
    [Min(0)] public int spawnClearRadius = 2;
    [Tooltip("Turn floor that cannot be reached from the spawn into walls")]
    public bool removeUnreachableFloor = true;

    [Header("Colors")]
    public Color floorColorA = new Color(0.00f, 0.59f, 0.00f);
    public Color floorColorB = new Color(0.00f, 0.39f, 0.59f);
    public Color wallColor = new Color(0.65f, 0.60f, 0.55f);

    [Header("Test player / camera (R = regenerate, WASD/arrows = move)")]
    public bool spawnTestPlayer = true;
    public float playerSpeed = 3f;
    public float playerRadius = 0.12f;
    public float cameraSize = 4f;
    public Camera cam;

    // 64x32 px diamond at 64 pixels per unit = 1 x 0.5 units (matches Grid cell size 1 x 0.5)
    const int PPU = 64;
    static readonly Vector2Int[] Dirs =
        { Vector2Int.right, Vector2Int.left, Vector2Int.up, Vector2Int.down };

    GameObject root;
    Tilemap floorMap, wallMap;
    Tile[] floorTiles;
    Tile wallTile;
    Sprite playerSprite;
    readonly List<Object> created = new List<Object>();

    Vector2Int spawnCell;
    Rigidbody2D playerRb;
    Vector2 moveInput;

    // ------------------------------------------------------------------ lifecycle

    void Start() => Generate();

    void Update()
    {
        moveInput = ReadMove();
        if (ReloadPressed()) Generate();
    }

    void FixedUpdate()
    {
        if (!playerRb) return;
        Vector2 dir = moveInput.normalized;
        Vector2 v = new Vector2(dir.x, dir.y * 0.5f) * playerSpeed; // y halved = iso projection
#if UNITY_6000_0_OR_NEWER
        playerRb.linearVelocity = v;
#else
        playerRb.velocity = v;
#endif
    }

    void LateUpdate()
    {
        if (!playerRb || !cam) return;
        Vector3 p = playerRb.transform.position;
        Vector3 target = new Vector3(p.x, p.y, -10f);
        cam.transform.position = Vector3.Lerp(cam.transform.position, target, 10f * Time.deltaTime);
    }

    void OnDestroy()
    {
        foreach (var o in created) if (o) Destroy(o);
        created.Clear();
    }

    // ------------------------------------------------------------------ generation

    [ContextMenu("Regenerate")]
    public void Generate()
    {
        EnsureAssets();

        if (root) { root.SetActive(false); Destroy(root); }
        playerRb = null;

        if (randomSeed) seed = Random.Range(0, int.MaxValue);
        var rng = new System.Random(seed);

        bool[,] wall = BuildLayout(rng);

        spawnCell = new Vector2Int(Mathf.Clamp(width / 2, 1, width - 2),
                                   Mathf.Clamp(height / 2, 1, height - 2));
        ClearSpawn(wall);
        if (removeUnreachableFloor) FillUnreachable(wall);

        BuildTilemaps(wall, rng);
        SetupCamera();
        if (spawnTestPlayer) SpawnPlayer();

        int floor = 0;
        foreach (bool w in wall) if (!w) floor++;
        Debug.Log($"IsoMap generated: seed={seed}, mode={mode}, floor={floor}/{width * height}");
    }

    bool[,] BuildLayout(System.Random rng)
    {
        var wall = new bool[width, height];

        if (mode == NoiseMode.Perlin)
        {
            float ox = (float)(rng.NextDouble() * 1000.0);
            float oy = (float)(rng.NextDouble() * 1000.0);
            for (int x = 0; x < width; x++)
                for (int y = 0; y < height; y++)
                    wall[x, y] = Mathf.PerlinNoise(ox + x * perlinScale, oy + y * perlinScale) < wallChance;
        }
        else
        {
            // White noise (also the starting point for Cave)
            for (int x = 0; x < width; x++)
                for (int y = 0; y < height; y++)
                    wall[x, y] = rng.NextDouble() < wallChance;

            if (mode == NoiseMode.Cave)
                for (int i = 0; i < caveSmoothing; i++) wall = Smooth(wall);
        }

        // Solid border: always, so nobody can walk off the map
        for (int x = 0; x < width; x++) { wall[x, 0] = true; wall[x, height - 1] = true; }
        for (int y = 0; y < height; y++) { wall[0, y] = true; wall[width - 1, y] = true; }

        return wall;
    }

    bool[,] Smooth(bool[,] src)
    {
        var dst = new bool[width, height];
        for (int x = 0; x < width; x++)
        {
            for (int y = 0; y < height; y++)
            {
                int n = 0;
                for (int dx = -1; dx <= 1; dx++)
                {
                    for (int dy = -1; dy <= 1; dy++)
                    {
                        if (dx == 0 && dy == 0) continue;
                        int nx = x + dx, ny = y + dy;
                        if (nx < 0 || ny < 0 || nx >= width || ny >= height || src[nx, ny]) n++;
                    }
                }
                dst[x, y] = n > 4 ? true : n < 4 ? false : src[x, y];
            }
        }
        return dst;
    }

    void ClearSpawn(bool[,] wall)
    {
        int r = spawnClearRadius;
        for (int dx = -r; dx <= r; dx++)
        {
            for (int dy = -r; dy <= r; dy++)
            {
                if (dx * dx + dy * dy > r * r) continue;
                int x = spawnCell.x + dx, y = spawnCell.y + dy;
                if (x < 1 || y < 1 || x >= width - 1 || y >= height - 1) continue; // keep border
                wall[x, y] = false;
            }
        }
        wall[spawnCell.x, spawnCell.y] = false;
    }

    // 4-connectivity on purpose: iso diamonds that are diagonal in grid space touch only at a vertex
    void FillUnreachable(bool[,] wall)
    {
        var seen = new bool[width, height];
        var queue = new Queue<Vector2Int>();
        queue.Enqueue(spawnCell);
        seen[spawnCell.x, spawnCell.y] = true;

        while (queue.Count > 0)
        {
            Vector2Int c = queue.Dequeue();
            foreach (Vector2Int d in Dirs)
            {
                int nx = c.x + d.x, ny = c.y + d.y;
                if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
                if (seen[nx, ny] || wall[nx, ny]) continue;
                seen[nx, ny] = true;
                queue.Enqueue(new Vector2Int(nx, ny));
            }
        }

        for (int x = 0; x < width; x++)
            for (int y = 0; y < height; y++)
                if (!wall[x, y] && !seen[x, y]) wall[x, y] = true;
    }

    // ------------------------------------------------------------------ tilemaps & colliders

    void BuildTilemaps(bool[,] wall, System.Random rng)
    {
        root = new GameObject("IsoMap");
        root.transform.SetParent(transform, false);

        var grid = root.AddComponent<Grid>();
        grid.cellLayout = GridLayout.CellLayout.Isometric;
        grid.cellSize = new Vector3(1f, 0.5f, 1f);

        floorMap = CreateLayer("Floor", 0, TilemapRenderer.Mode.Chunk);
        wallMap = CreateLayer("Walls", 1, TilemapRenderer.Mode.Individual);

        var floorArr = new TileBase[width * height];
        var wallArr = new TileBase[width * height];
        for (int y = 0; y < height; y++)
        {
            for (int x = 0; x < width; x++)
            {
                int i = x + y * width; // SetTilesBlock order: x fastest
                if (wall[x, y]) wallArr[i] = wallTile;
                else floorArr[i] = floorTiles[rng.Next(floorTiles.Length)];
            }
        }

        var area = new BoundsInt(0, 0, 0, width, height, 1);
        floorMap.SetTilesBlock(area, floorArr);
        wallMap.SetTilesBlock(area, wallArr);

        // Colliders are added AFTER the tiles are set, so the first generation already includes them.
        AddWallPhysics(wallMap.gameObject);
    }

    Tilemap CreateLayer(string layerName, int sortingOrder, TilemapRenderer.Mode renderMode)
    {
        var go = new GameObject(layerName);
        go.transform.SetParent(root.transform, false);
        var map = go.AddComponent<Tilemap>();
        var rend = go.AddComponent<TilemapRenderer>();
        rend.sortingOrder = sortingOrder;
        rend.mode = renderMode;
        return map;
    }

    static void AddWallPhysics(GameObject go)
    {
        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Static;

        var tc = go.AddComponent<TilemapCollider2D>();
        var cc = go.AddComponent<CompositeCollider2D>();
        cc.geometryType = CompositeCollider2D.GeometryType.Polygons;
        cc.generationType = CompositeCollider2D.GenerationType.Synchronous;
#if UNITY_2022_2_OR_NEWER
        tc.compositeOperation = Collider2D.CompositeOperation.Merge;
#else
        tc.usedByComposite = true;
#endif
    }

    // ------------------------------------------------------------------ camera & player

    void SetupCamera()
    {
        if (!cam) cam = Camera.main;
        if (!cam) return;

        cam.orthographic = true;
        // Needed for correct draw order of iso objects: sort by world Y
        cam.transparencySortMode = TransparencySortMode.CustomAxis;
        cam.transparencySortAxis = Vector3.up;

        // World bounds of the whole map
        Vector3 a = floorMap.GetCellCenterWorld(new Vector3Int(0, 0, 0));
        var b = new Bounds(a, Vector3.zero);
        b.Encapsulate(floorMap.GetCellCenterWorld(new Vector3Int(width - 1, 0, 0)));
        b.Encapsulate(floorMap.GetCellCenterWorld(new Vector3Int(0, height - 1, 0)));
        b.Encapsulate(floorMap.GetCellCenterWorld(new Vector3Int(width - 1, height - 1, 0)));
        b.Expand(new Vector3(1f, 1.5f, 0f)); // half a cell + wall height

        if (spawnTestPlayer)
        {
            cam.orthographicSize = cameraSize;
        }
        else
        {
            cam.transform.position = new Vector3(b.center.x, b.center.y, -10f);
            cam.orthographicSize = Mathf.Max(b.size.y / 2f, b.size.x / 2f / cam.aspect) * 1.05f;
        }
    }

    void SpawnPlayer()
    {
        var p = new GameObject("TestPlayer");
        p.transform.SetParent(root.transform, false);
        p.transform.position = floorMap.GetCellCenterWorld(new Vector3Int(spawnCell.x, spawnCell.y, 0));

        var sr = p.AddComponent<SpriteRenderer>();
        sr.sprite = playerSprite;
        sr.sortingOrder = 1; // same order as walls -> sorted by Y against them

        playerRb = p.AddComponent<Rigidbody2D>();
        playerRb.gravityScale = 0f;
        playerRb.freezeRotation = true;
        playerRb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
        playerRb.interpolation = RigidbodyInterpolation2D.Interpolate;

        var col = p.AddComponent<CircleCollider2D>();
        col.radius = playerRadius;

        if (cam)
            cam.transform.position = new Vector3(p.transform.position.x, p.transform.position.y, -10f);
    }

    // ------------------------------------------------------------------ procedural sprites & tiles

    void EnsureAssets()
    {
        if (wallTile) return;

        floorTiles = new[]
        {
            MakeTile(MakeFloorSprite(floorColorA), Tile.ColliderType.None),
            MakeTile(MakeFloorSprite(floorColorB), Tile.ColliderType.None),
        };
        // Grid collider = exact cell diamond, regardless of the sprite
        wallTile = MakeTile(MakeWallSprite(wallColor), Tile.ColliderType.Grid);

        playerSprite = MakePlayerSprite();
    }

    Tile MakeTile(Sprite sprite, Tile.ColliderType collider)
    {
        var t = ScriptableObject.CreateInstance<Tile>();
        t.sprite = sprite;
        t.colliderType = collider;
        created.Add(t);
        return t;
    }

    Sprite BuildSprite(Color32[] pixels, int w, int h, Vector2 pivot, float ppu)
    {
        var tex = new Texture2D(w, h, TextureFormat.RGBA32, false)
        {
            filterMode = FilterMode.Point,
            wrapMode = TextureWrapMode.Clamp
        };
        tex.SetPixels32(pixels);
        tex.Apply();
        var sprite = Sprite.Create(tex, new Rect(0, 0, w, h), pivot, ppu);
        created.Add(tex);
        created.Add(sprite);
        return sprite;
    }

    static Color Shade(Color c, float k) => new Color(c.r * k, c.g * k, c.b * k, 1f);

    // 64x32 diamond
    Sprite MakeFloorSprite(Color top)
    {
        const int W = 64, H = 32;
        var px = new Color32[W * H];
        Color edge = Shade(top, 0.7f);
        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W; x++)
            {
                float d = Mathf.Abs(x + 0.5f - W / 2f) / (W / 2f) + Mathf.Abs(y + 0.5f - H / 2f) / (H / 2f);
                if (d <= 1f) px[y * W + x] = d > 0.92f ? edge : top;
            }
        }
        return BuildSprite(px, W, H, new Vector2(0.5f, 0.5f), PPU);
    }

    // 64x48 cube: bottom diamond (y 0..32) is the footprint, top face is raised by 16 px.
    // Pivot sits in the footprint centre so it lines up with the grid cell and its collider.
    Sprite MakeWallSprite(Color top)
    {
        const int W = 64, H = 48;
        var px = new Color32[W * H];
        Color left = Shade(top, 0.6f), right = Shade(top, 0.8f), edge = Shade(top, 0.4f);
        for (int y = 0; y < H; y++)
        {
            float yy = y + 0.5f;
            for (int x = 0; x < W; x++)
            {
                float d = Mathf.Abs(x + 0.5f - W / 2f) / (W / 2f);
                float lo = 16f * d, mid = 16f + 16f * d, hi = 48f - 16f * d;
                if (yy < lo || yy > hi) continue;

                Color c;
                if (yy >= mid) c = top;
                else c = x < W / 2 ? left : right;
                if (yy < lo + 1f || yy > hi - 1f) c = edge;
                px[y * W + x] = c;
            }
        }
        return BuildSprite(px, W, H, new Vector2(0.5f, 16f / 48f), PPU);
    }

    Sprite MakePlayerSprite()
    {
        const int S = 16;
        var px = new Color32[S * S];
        for (int y = 0; y < S; y++)
        {
            for (int x = 0; x < S; x++)
            {
                float dx = x + 0.5f - S / 2f, dy = y + 0.5f - S / 2f;
                if (dx * dx + dy * dy <= (S / 2f) * (S / 2f)) px[y * S + x] = new Color32(255, 220, 60, 255);
            }
        }
        // Sprite diameter == collider diameter
        return BuildSprite(px, S, S, new Vector2(0.5f, 0.5f), S / (playerRadius * 2f));
    }

    // ------------------------------------------------------------------ input (old + new Input System)

    static Vector2 ReadMove()
    {
#if ENABLE_INPUT_SYSTEM
        var k = Keyboard.current;
        if (k == null) return Vector2.zero;
        float x = (k.dKey.isPressed || k.rightArrowKey.isPressed ? 1f : 0f)
                - (k.aKey.isPressed || k.leftArrowKey.isPressed ? 1f : 0f);
        float y = (k.wKey.isPressed || k.upArrowKey.isPressed ? 1f : 0f)
                - (k.sKey.isPressed || k.downArrowKey.isPressed ? 1f : 0f);
        return new Vector2(x, y);
#else
        return new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
#endif
    }

    static bool ReloadPressed()
    {
#if ENABLE_INPUT_SYSTEM
        return Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame;
#else
        return Input.GetKeyDown(KeyCode.R);
#endif
    }
}
"""