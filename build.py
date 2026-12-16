"""MI50 rear adapter. OCP 7.8, mm. Z runs from card toward blower."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'SolidCraft-Manifold/tools/python'))
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer

def loft(*sections):
    op=BRepOffsetAPI_ThruSections(True,True,1e-6)
    op.CheckCompatibility(False)
    for z,pts in sections:
        poly=BRepBuilderAPI_MakePolygon()
        for x,y in pts: poly.Add(gp_Pnt(x,y,z))
        poly.Close()
        op.AddWire(poly.Wire())
    op.Build()
    return op.Shape()
def slab(profile,z,end):
    return loft((z,profile),(end,profile))
def rect(x,y,u,v):
    return [(x,y),(u,y),(u,v),(x,v)]
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def join(a,b):return BRepAlgoAPI_Fuse(a,b).Shape()
def drill(a,x,y,z,r,length,axis=(0,0,1)):
    return cut(a,BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(*axis)),r,length).Shape())
def export(shape,name):
    assert BRepCheck_Analyzer(shape).IsValid(),name
    ex=TopExp_Explorer(shape,TopAbs_SOLID)
    assert ex.More()
    ex.Next()
    assert not ex.More()
    writer=STEPControl_Writer()
    writer.Transfer(shape,STEPControl_AsIs)
    writer.Write(str(root/(name+'.step')))
    BRepMesh_IncrementalMesh(shape,.025,False,.12,True).Perform()
    mesh=StlAPI_Writer()
    mesh.ASCIIMode=False
    mesh.Write(shape,str(root/(name+'.stl')))

# Rear face measurements taken from issuj's MI50 Sunon adapter.
holes=[(8,-29.5),(24,-29.5),(40,-29.5),(92,-27)]
port=[(1,-1),(96,-1),(96,-12),(47,-12),(44,-15),(44,-24),(1,-24)]
rim=[(-1.5,1.5),(98.5,1.5),(98.5,-14.5),(48,-14.5),(46.5,-16),(46.5,-26.5),(-1.5,-26.5)]
plate_outline=[(-1.5,1.5),(98.5,1.5),(98.5,-34),(88.5,-34),(88.5,-23),(85.5,-20),(51,-20),(48,-23),(48,-34),(-1.5,-34)]
plate=cut(slab(plate_outline,0,3),slab(port,-1,4))
for x,y in holes:plate=drill(plate,x,y,-1,1.8,5)
# Outlet is offset toward the deep half of the intake. The plateau protects the plug bay.
throat=[(-10.5,-2),(44.5,-2),(44.5,-31),(41,-31),(38,-31),(35,-31),(-10.5,-31)]
shell=[(-14,2),(48,2),(48,-35),(42,-35),(39,-35),(36,-35),(-14,-35)]
def passage(start,finish,z0,z1):
    return loft((z0,start),(15,start),(46,finish),(z1,finish))
duct=cut(passage(rim,shell,3,49),passage(port,throat,2,50))
# Mating lugs sit outside the airflow. Right lug clears the screw at x=92.
for left,right,cx in [(-11,0,-6.2),(97,108,103.2)]:
    lug=rect(left,-14,right,1)
    plate=drill(join(plate,slab(lug,0,3)),cx,-6.5,-1,1.7,5)
    duct=drill(join(duct,slab(lug,3,7)),cx,-6.5,2,1.7,6)
# Socket accepts the 58 x 33 nominal discharge with 0.6 mm clearance per face.
socket=cut(slab(rect(-14.6,-35.6,48.6,2.6),48.5,56),slab(rect(-12.6,-33.6,46.6,.6),49,57))
socket=cut(socket,slab(throat,48,50))
duct=join(duct,socket)
# Tie loops beside the nozzle; run each tie through a separate factory ear.
for x,cx in [(-23,-19),(48,53)]:
    lug=slab(rect(x,-23,x+9,-10),47,56)
    duct=drill(join(duct,lug),cx,-24,51.5,2.1,16,(0,1,0))
export(plate,'01-MI50-plate')
export(duct,'02-B97-duct')
export(socket,'Test-outlet-ring')
assembly=STEPControl_Writer()
for item in (plate,duct): assembly.Transfer(item,STEPControl_AsIs)
assembly.Write(str(root/'MI50-assembly.step'))
