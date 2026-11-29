"""Independent sampled mesh-to-mesh distance screening.

Compare points to the opposing *triangles*, not merely to mesh vertices.
Both directions are required. No alignment, scaling or repair is performed.
"""
import json
from pathlib import Path
import numpy as np
import trimesh

CHORD_MM = 0.02
TOLERANCE_MM = 0.05
AREA_SAMPLES = 4096
CENTROID_SAMPLES = 4096
SEED = 20261129
BATCH = 16


def export_stl(native, folder, run_cli):
    """Export a saved native model in its original world coordinates."""
    folder = Path(folder)
    path = folder / "model.stl"
    request = folder / "stl-request.json"
    response = folder / "stl-response.json"
    request.write_text(json.dumps({"commands":[{"command":"file.export",
        "params":{"path":str(path.resolve()),"format":"stl","chord":CHORD_MM,
                  "lay_on_print_faces":False}}]},indent=2)+"\n")
    result = run_cli("solidcraft-cli", ["run",str(request),"--in",str(native),
        "--param-check","strict","--results","--json-out",str(response),"--quiet"], timeout=240)
    (folder/"stl-stdout.txt").write_text(result.stdout,encoding="utf-8")
    (folder/"stl-stderr.txt").write_text(result.stderr,encoding="utf-8")
    rows = json.loads(response.read_text())
    if not isinstance(rows,list) or len(rows)!=1 or rows[0].get("skipped"):
        raise ValueError("Incomplete STL export")
    if not path.is_file() or path.stat().st_size<=84:
        raise ValueError("Missing or empty STL")
    return path, rows[0]


def load_mesh(path):
    mesh = trimesh.load(str(path),force="mesh",process=False)
    if not isinstance(mesh,trimesh.Trimesh) or not len(mesh.faces) or not np.isfinite(mesh.vertices).all():
        raise ValueError("Invalid STL geometry")
    # Keep every triangle; merge only identical vertex coordinates for topology.
    mesh.merge_vertices(digits_vertex=12)
    return mesh


def sample(mesh):
    """Use deterministic area-weighted points and triangle-centroid coverage."""
    areas = np.asarray(mesh.area_faces)
    if not np.isfinite(areas).all() or areas.sum()<=0:
        raise ValueError("Invalid triangle areas")
    rng = np.random.default_rng(SEED)
    ids = rng.choice(len(areas),size=AREA_SAMPLES,p=areas/areas.sum())
    triangles = mesh.triangles[ids]
    uv = rng.random((AREA_SAMPLES,2))
    outside = uv.sum(axis=1)>1
    uv[outside] = 1-uv[outside]
    points = triangles[:,0]+uv[:,0,None]*(triangles[:,1]-triangles[:,0])+uv[:,1,None]*(triangles[:,2]-triangles[:,0])
    ids = np.linspace(0,len(areas)-1,min(len(areas),CENTROID_SAMPLES),dtype=int)
    return np.concatenate([points,mesh.triangles_center[ids]])


def directed(source,target):
    points = sample(source)
    distances = []
    for start in range(0,len(points),BATCH):
        _, d, _ = trimesh.proximity.closest_point(target,points[start:start+BATCH])
        distances.extend(d)
    d = np.asarray(distances)
    if len(d)!=len(points) or not np.isfinite(d).all():
        raise ValueError("Nonfinite surface distance")
    index = int(np.argmax(d))
    return {"samples":len(d),"max_mm":float(d[index]),"p95_mm":float(np.quantile(d,.95)),
            "rms_mm":float(np.sqrt(np.mean(d*d))),"worst_point_mm":points[index].tolist(),
            "over_tolerance":int(np.count_nonzero(d>TOLERANCE_MM))}


def compare_surfaces(a,b):
    first,second = directed(a,b), directed(b,a)
    def info(mesh):
        return {"triangles":len(mesh.faces),"watertight":bool(mesh.is_watertight),
                "bounds_mm":mesh.bounds.tolist(),"mesh_volume_mm3":float(mesh.volume)}
    return {"schema":"surface-comparison/1",
            "method":"bidirectional sampled point-to-triangle distance, fixed world coordinates",
            "chord_mm":CHORD_MM,"tolerance_mm":TOLERANCE_MM,"seed":SEED,
            "area_samples":AREA_SAMPLES,"max_centroid_samples":CENTROID_SAMPLES,
            "source":info(a),"candidate":info(b),
            "source_to_candidate":first,"candidate_to_source":second,
            "status":"pass" if max(first["max_mm"],second["max_mm"])<=TOLERANCE_MM else "different",
            "limitations":["Finite sampling of tessellated surfaces, not exact BREP equivalence.",
                "Exporter warnings and mesh topology are separate evidence."]}


def measure(baseline, candidate, run_cli):
    original,source_export=export_stl(baseline/"model.sc",baseline,run_cli)
    reconstructed,target_export=export_stl(candidate/"model.sc",candidate,run_cli)
    result=compare_surfaces(load_mesh(original),load_mesh(reconstructed))
    result["source_export"]=source_export
    result["candidate_export"]=target_export
    return result
