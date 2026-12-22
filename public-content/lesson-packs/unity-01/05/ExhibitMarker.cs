using UnityEngine;
public class ExhibitMarker : MonoBehaviour
{
    [SerializeField] private Transform[] cubes = new Transform[3];
    private void Start()
    {
        if (cubes.Length != 3 || cubes[0] == null || cubes[1] == null || cubes[2] == null ||
            cubes[0] == cubes[1] || cubes[1] == cubes[2] || cubes[0] == cubes[2]) return;
        int offset = 11 / 3;
        foreach (Transform cube in cubes)
        {
            cube.position += new Vector3(offset, 0f, 0f);
            cube.Rotate(0f, 30f, 0f, Space.World);
            Debug.Log($"{cube.name}: {cube.position}, Y rotation {cube.eulerAngles.y:F0}°");
        }
    }
}
