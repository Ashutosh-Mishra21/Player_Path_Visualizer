MAP_CONFIG = {
    "AmbroseValley": {"scale": 900, "origin_x": -370, "origin_z": -473},
    "GrandRift": {"scale": 581, "origin_x": -290, "origin_z": -290},
    "Lockdown": {"scale": 1000, "origin_x": -500, "origin_z": -500},
}


def world_to_pixel(x, z, map_id):

    config = MAP_CONFIG[map_id]

    scale = config["scale"]
    origin_x = config["origin_x"]
    origin_z = config["origin_z"]

    u = (x - origin_x) / scale
    v = (z - origin_z) / scale

    pixel_x = u * 1024
    pixel_y = (1 - v) * 1024

    return pixel_x, pixel_y


def add_pixel_coordinates(df):

    xs = []
    ys = []

    for _, row in df.iterrows():

        px, py = world_to_pixel(row["x"], row["z"], row["map_id"])

        xs.append(px)
        ys.append(py)

    df["pixel_x"] = xs
    df["pixel_y"] = ys

    return df
