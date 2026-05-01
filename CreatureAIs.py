using UnityEngine;

public class MouseTracker : MonoBehaviour
{
    [SerializeField] float speed = 7f;
    [SerializeField] float smoothing = 0.15f;
    [SerializeField] float size = 0.5f;

    Vector2 pos;
    Vector2 velo;
    float maxSpeed;

    void Start()
    {
        pos = transform.position;
        maxSpeed = speed;
    }

    void Update()
    {
        // Get mouse position in world space
        Vector3 mousePos = Camera.main.ScreenToWorldPoint(Input.mousePosition);
        mousePos.z = 0f;
        Vector2 mouse = mousePos;

        // Calculate desired velocity toward the mouse
        Vector2 desired = (mouse - pos) * smoothing;

        // If moving too fast, allow max speed to ramp up
        if (desired.magnitude > speed)
            maxSpeed += Time.deltaTime * 60f; // roughly like +1 per frame in Python
        else
            maxSpeed = speed;

        // Clamp velocity magnitude
        desired = desired.normalized * Mathf.Clamp(desired.magnitude, 0f, maxSpeed);

        // Update position
        velo = desired;
        pos += velo * Time.deltaTime * 60f; // scale to Unity’s frame rate

        transform.position = pos;

        // Optional: draw debug line to cursor
        Debug.DrawLine(pos, mouse, Color.red);
    }
}
