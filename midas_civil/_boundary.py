from ._mapi import MidasAPI
# from ._model import *
from ._node import Node
from ._group import Group

def convList(item):
        if type(item)!=list:
            return [item]
        else:
            return item


# -----  Extend for list of nodes/elems -----

def _ADD_Support(self):
    if isinstance(self.NODE,int):
        Boundary.Support.sups.append(self)
    elif isinstance(self.NODE,list):
        for nID in self.NODE:
            Boundary.Support(nID,self.CONST,self.GROUP)


class Boundary:

    @classmethod
    def create(cls):
        """Creates Boundary elements in MIDAS Civil NX"""
        if cls.Support.sups!=[]: cls.Support.create()
        if cls.ElasticLink.links!=[]: cls.ElasticLink.create()
        if cls.RigidLink.links!=[]: cls.RigidLink.create()
        if cls.MLFC.func!=[]: cls.MLFC.create()
        if cls.PointSpring.springs!=[]: cls.PointSpring.create()
        if cls.GeneralSpringType.data!=[]: cls.GeneralSpringType.create()
        if cls.GeneralSpring.data!=[]: cls.GeneralSpring.create()

    
    @classmethod
    def delete(cls):
        """Delets Boundary elements from MIDAS Civil NX and Python"""
        cls.Support.delete()
        cls.ElasticLink.delete()
        cls.RigidLink.delete()
        cls.MLFC.delete()
        cls.PointSpring.delete()
        cls.GeneralSpringType.delete()
        cls.GeneralSpring.delete()

    @classmethod
    def clear(cls):
        """Clear Boundary elements from Python"""
        cls.Support.clear()
        cls.ElasticLink.clear()
        cls.RigidLink.clear()
        cls.MLFC.clear()
        cls.PointSpring.clear()
        cls.GeneralSpringType.clear()
        cls.GeneralSpring.clear()

    @classmethod
    def sync(cls):
        """Sync Boundary elements from MIDAS Civil NX to Python"""
        cls.Support.sync()
        cls.ElasticLink.sync()
        cls.RigidLink.sync()
        cls.MLFC.sync()
        cls.PointSpring.sync()
        cls.GeneralSpringType.sync()
        cls.GeneralSpring.sync()


    class Support:
        """Create Support Object in Python \n\nNode ID, Constraint, Boundary Group.  Sample: Support(3, "1110000") or Support(3, "pin").  \nValid inputs for DOF are 1s and 0s or "pin", "fix", "free" (no capital letters).  
        \nIf more than 7 characters are entered, then only first 7 characters will be considered to define constraint."""
        sups = []
        def __init__(self, node, constraint, group = ""):
            if not isinstance(constraint, str): constraint = str(constraint)
            if constraint == "pin": constraint = "111"
            if constraint == "fix": constraint = "1111111"
            if constraint == "roller": constraint = "001"
            if len(constraint) < 7: constraint = constraint + '0' * (7-len(constraint))
            if len(constraint) > 7: constraint = constraint[:7]
            string = ''.join(['1' if char != '0' else '0' for char in constraint])

            # Check if group exists, create if not
            if group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Boundary.json()["Assign"].values()]
                if group in a:
                    chk = 1
                if chk == 0:
                    Group.Boundary(group)

            self.NODE = node
            self.CONST = string
            self.GROUP = group
            self.ID = len(Boundary.Support.sups) + 1
            _ADD_Support(self)
    
        @classmethod
        def json(cls):
            """Creates JSON from Supports objects defined in Python"""
            json = {"Assign":{}}
            ng = []
            for i in Boundary.Support.sups:
                if i.NODE in Node.ids:
                    json["Assign"][i.NODE] = {"ITEMS":
                            [{"ID": i.ID,
                            "CONSTRAINT":i.CONST,
                            "GROUP_NAME": i.GROUP}]
                            }
                if i.NODE not in Node.ids: ng.append(i.NODE)
            if len(ng) > 0: print("These nodes are not defined: ", ng)
            return json
        
        @staticmethod
        def create():
            """Creates Supports in MIDAS Civil NX"""
            MidasAPI("PUT","/db/cons",Boundary.Support.json())
            
        @staticmethod
        def get():
            """Get the JSON of Supports from MIDAS Civil NX"""
            return MidasAPI("GET","/db/cons")
        
        @staticmethod
        def sync():
            """Sync Supports from MIDAS Civil NX to Python"""
            a = Boundary.Support.get()
            if a != {'message': ''}:
                if list(a['CONS'].keys()) != []:
                    Boundary.Support.sups = []
                    for j in a['CONS'].keys():
                        Boundary.Support(int(j),a['CONS'][j]['ITEMS'][0]['CONSTRAINT'])
        
        @staticmethod
        def delete():
            """Delete Supports from MIDAS Civil NX and Python"""
            Boundary.Support.clear()
            return MidasAPI("DELETE","/db/cons")

        @staticmethod
        def clear():
            """Delete Supports from Python"""
            Boundary.Support.sups=[]




    #---------------------------------------------------------------------------------------------------------------
    #Class to define Elastic Links:
    class ElasticLink:

        # list to store all link instances
        links = []
        
        def __init__(self, 
                    i_node: int, 
                    j_node: int, 
                    group: str = "", 
                    id: int = None, 
                    link_type: str = "GEN",
                    sdx: float = 0, 
                    sdy: float = 0, 
                    sdz: float = 0, 
                    srx: float = 0, 
                    sry: float = 0, 
                    srz: float = 0, 
                    shear: bool = False, 
                    dr_y: float = 0.5, 
                    dr_z: float = 0.5, 
                    beta_angle: float = 0, 
                    dir: str = "Dy", 
                    func_id: int = 1, 
                    distance_ratio: float = 0):
            """
            Elastic link. 
            Parameters:
                i_node: The first node ID
                j_node: The second node ID
                group: The group name (default "")
                id: The link ID (optional)
                link_type: Type of link (GEN, RIGID, TENS, COMP, MULTI LINEAR, SADDLE, RAIL INTERACT) (default "GEN")
                sdx: Spring stiffness in X direction (default 0)
                sdy: Spring stiffness in Y direction (default 0)
                sdz: Spring stiffness in Z direction (default 0)
                srx: Rotational stiffness around X axis (default 0)
                sry: Rotational stiffness around Y axis (default 0)
                srz: Rotational stiffness around Z axis (default 0)
                shear: Consider shear effects (default False)
                dr_y: Distance ratio for Y direction (default 0.5)
                dr_z: Distance ratio for Z direction (default 0.5)
                beta_angle: Rotation angle in degrees (default 0)
                dir: Direction for MULTI LINEAR or RAIL INTERACT links (default "Dy")
                func_id: Function ID for MULTI LINEAR or RAIL INTERACT links (default 1)
                distance_ratio: Distance ratio for MULTI LINEAR or RAIL INTERACT links (default 0)
            
            Examples:
                ```python
                # General link with all stiffness parameters
                ElasticLink(1, 2, "Group1", 1, "GEN", 1000, 1000, 1000, 100, 100, 100)     
                # Rigid link
                ElasticLink(3, 4, "Group2", 2, "RIGID")
                # Tension-only link
                ElasticLink(5, 6, "Group3", 3, "TENS", 500)
                # Compression-only link
                ElasticLink(7, 8, "Group4", 4, "COMP", 500)
                # Rail Track Type link
                ElasticLink(9, 10, "Group5", 5, "RAIL INTERACT", dir="Dy", func_id=1)
                # Multi Linear Link
                ElasticLink(11, 12, "Group6", 6, "MULTI LINEAR", dir="Dy", func_id=1)
                # Saddle type link
                ElasticLink(13, 14, "Group7", 7, "SADDLE")
                ```
            """
            # Check if group exists, create if not
            if group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Boundary.json()["Assign"].values()]
                if group in a:
                    chk = 1
                if chk == 0:
                    Group.Boundary(group)
                    
            # Validate link type
            valid_types = ["GEN", "RIGID", "TENS", "COMP", "MULTI LINEAR", "SADDLE", "RAIL INTERACT"]
            if link_type not in valid_types:
                link_type = "GEN"
                
            # Validate direction for MULTI LINEAR
            if link_type == "MULTI LINEAR":
                valid_directions = ["Dx", "Dy", "Dz", "Rx", "Ry", "Rz"]
                if dir not in valid_directions:
                    dir = "Dy"
                    
            # Validate direction for RAIL INTERACT
            if link_type == "RAIL INTERACT":
                valid_directions = ["Dy", "Dz"]
                if dir not in valid_directions:
                    dir = "Dy"
            
            self.I_NODE = i_node
            self.J_NODE = j_node
            self.GROUP_NAME = group
            self.LINK_TYPE = link_type
            self.ANGLE = beta_angle
            
            # Parameters for all link types
            self.SDx = sdx
            self.SDy = sdy
            self.SDz = sdz
            self.SRx = srx
            self.SRy = sry
            self.SRz = srz
            self.bSHEAR = shear
            self.DR_Y = dr_y
            self.DR_Z = dr_z
            
            # Parameters for MULTI LINEAR and RAIL INTERACT
            self.Direction = dir
            self.Function_ID = func_id
            self.Distance_ratio = distance_ratio
            
            # Auto-assign ID if not provided
            if id is None:
                self.ID = len(Boundary.ElasticLink.links) + 1
            else:
                self.ID = id
                
            # Add to static list
            Boundary.ElasticLink.links.append(self)
        
        @classmethod
        def json(cls):
            """
            Converts ElasticLink data to JSON format for API submission.
            Example:
                # Get the JSON data for all links
                json_data = ElasticLink.json()
                print(json_data)
            """
            data = {}
            
            for link in cls.links:
                link_data = {
                    "NODE": [link.I_NODE, link.J_NODE],
                    "LINK": link.LINK_TYPE,
                    "ANGLE": link.ANGLE,
                    "BNGR_NAME": link.GROUP_NAME
                }
                
                # Add type-specific parameters
                if link.LINK_TYPE == "GEN":
                    link_data["R_S"] = [False] * 6
                    link_data["SDR"] = [
                        link.SDx,
                        link.SDy,
                        link.SDz,
                        link.SRx,
                        link.SRy,
                        link.SRz
                    ]
                    link_data["bSHEAR"] = link.bSHEAR
                    if link.bSHEAR:
                        link_data["DR"] = [link.DR_Y, link.DR_Z]
                    else:
                        link_data["DR"] = [0.5, 0.5]
                    
                elif link.LINK_TYPE in ["TENS", "COMP"]:
                    link_data["SDR"] = [link.SDx, 0, 0, 0, 0, 0]
                    link_data["bSHEAR"] = link.bSHEAR
                    if link.bSHEAR:
                        link_data["DR"] = [link.DR_Y, link.DR_Z]
                    else:
                        link_data["DR"] = [0.5, 0.5]
                        
                elif link.LINK_TYPE == "MULTI LINEAR":
                    direction_mapping = {
                        "Dx": 0, "Dy": 1, "Dz": 2, "Rx": 3, "Ry": 4, "Rz": 5
                    }
                    link_data["DIR"] = direction_mapping.get(link.Direction, 0)
                    link_data["MLFC"] = link.Function_ID
                    link_data["DRENDI"] = link.Distance_ratio
                    
                elif link.LINK_TYPE == "RAIL INTERACT":
                    direction_mapping = {"Dy": 1, "Dz": 2}
                    link_data["DIR"] = direction_mapping.get(link.Direction, 0)
                    link_data["RLFC"] = link.Function_ID
                    link_data["bSHEAR"] = link.bSHEAR
                    if link.bSHEAR:
                        link_data["DEENDI"] = link.Distance_ratio
                    else:
                        link_data["DR"] = [0.5, 0.5]
                    
                data[link.ID] = link_data
                
            return {"Assign": data}
        
        @classmethod
        def create(cls):
            """
            Sends all ElasticLink data to Midas API.
            Example:
                ElasticLink(1, 2, "Group1", 1, "GEN", 1000, 1000, 1000, 100, 100, 100)
                # Send to the API
                ElasticLink.create()
            """
            MidasAPI("PUT", "/db/elnk", cls.json())
        
        @classmethod
        def get(cls):
            """
            Retrieves ElasticLink data from Midas API.
            Example:
                api_data = ElasticLink.get()
                print(api_data)
            """
            return MidasAPI("GET", "/db/elnk")
        
        @classmethod
        def sync(cls):
            """
            Updates the ElasticLink class with data from the Midas API.
            Example:
                ElasticLink.sync()
            """
            cls.links = []
            a = cls.get()
            
            if a != {'message': ''}:
                for link_id, link_data in a.get("ELNK", {}).items(): 
                    sdx = sdy = sdz = srx = sry = srz = 0
                    shear = False
                    dr_y = dr_z = 0.5
                    direction = "Dy"
                    func_id = 1
                    distance_ratio = 0

                    if link_data["LINK"] == "GEN" and "SDR" in link_data:
                        sdx, sdy, sdz, srx, sry, srz = link_data["SDR"]
                        shear = link_data.get("bSHEAR")
                        if shear and "DR" in link_data:
                            dr_y, dr_z = link_data["DR"]

                    elif link_data["LINK"] in ["TENS", "COMP"] and "SDR" in link_data:
                        sdx = link_data["SDR"][0]
                        shear = link_data.get("bSHEAR")
                        if shear and "DR" in link_data:
                            dr_y, dr_z = link_data["DR"]

                    elif link_data["LINK"] == "MULTI LINEAR":
                        dir_mapping = {0: "Dx", 1: "Dy", 2: "Dz", 3: "Rx", 4: "Ry", 5: "Rz"}
                        direction = dir_mapping.get(link_data.get("DIR"), "Dy")
                        func_id = link_data.get("MLFC")
                        distance_ratio = link_data.get("DRENDI")

                    elif link_data["LINK"] == "RAIL INTERACT":
                        dir_mapping = {1: "Dy", 2: "Dz"}
                        direction = dir_mapping.get(link_data.get("DIR"), "Dy")
                        func_id = link_data.get("RLFC")
                        shear = link_data.get("bSHEAR")
                        if shear and "DEENDI" in link_data:
                            distance_ratio = link_data["DEENDI"]

                    Boundary.ElasticLink(
                        link_data["NODE"][0],
                        link_data["NODE"][1],
                        link_data.get("BNGR_NAME"),
                        int(link_id),
                        link_data["LINK"],
                        sdx, sdy, sdz, srx, sry, srz,
                        shear, dr_y, dr_z,
                        link_data.get("ANGLE"),
                        direction, func_id, distance_ratio
                    )
        
        @classmethod
        def delete(cls):
            """
            Deletes all elastic links from the database and resets the class.
            Example:sss
                ElasticLink.delete()
            """
            cls.clear()

        @classmethod
        def clear(cls):
            """
            Deletes all elastic links from the database and resets the class.
            Example:sss
                ElasticLink.delete()
            """
            cls.links = []
    #---------------------------------------------------------------------------------------------------------------


    #Class to define Rigid  Links:
    class RigidLink:

        links = []
        
        def __init__(self, 
                    master_node: int, 
                    slave_nodes: list, 
                    group: str = "", 
                    id: int = None, 
                    dof: int = 111111,):
            """
            Rigid link. 
            Parameters:
                master_node: The first node ID
                slave_nodes: The second node ID
                group: The group name (default "")
                id: The link ID (optional)
                dof: Fixity of link (default 111111)
            
            Examples:
                ```python
                # General link with all stiffness parameters
                RigidLink(1, [2,3], "Group1", 1, 111000)
                ```
            """

            # Check if group exists, create if not
            if group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Boundary.json()["Assign"].values()]
                if group in a:
                    chk = 1
                if chk == 0:
                    Group.Boundary(group)
                    
            
            self.M_NODE = master_node
            self.S_NODE = convList(slave_nodes)
            self.GROUP_NAME = group
            self.DOF = dof

            # Auto-assign ID if not provided
            if id is None:
                self.ID = len(Boundary.RigidLink.links) + 1
            else:
                self.ID = id
                
            # Add to static list
            Boundary.RigidLink.links.append(self)
        

        @classmethod
        def json(cls):
            """
            Converts RigidLink data to JSON format for API submission.
            Example:
                # Get the JSON data for all links
                json_data = RigidLink.json()
                print(json_data)
            """
            json = {"Assign": {}}
            for link in cls.links:
                if link.M_NODE not in list(json["Assign"].keys()):
                    json["Assign"][link.M_NODE] = {"ITEMS": []}

                json["Assign"][link.M_NODE]["ITEMS"].append({
                    "ID": link.ID,
                    "GROUP_NAME": link.GROUP_NAME,
                    "DOF": link.DOF,
                    "S_NODE": convList(link.S_NODE),
                })
            return json
        
        @classmethod
        def create(cls):
            """
            Sends all RigidLink data to Midas API.
            Example:
                RigidLink(1, 2, "Group1", 1, "GEN", 1000, 1000, 1000, 100, 100, 100)
                # Send to the API
                RigidLink.create()
            """
            MidasAPI("PUT", "/db/RIGD", cls.json())
        
        @classmethod
        def get(cls):
            """
            Retrieves Rigid Link data from Midas API.
            Example:
                api_data = RigidLink.get()
                print(api_data)
            """
            return MidasAPI("GET", "/db/RIGD")
        
        @classmethod
        def sync(cls):
            """
            Updates the RigidLink class with data from the Midas API.
            Example:
                RigidLink.sync()
            """
            cls.links = []
            a = cls.get()
            if a != {'message': ''}:
                for i in a['RIGD'].keys():
                    for j in range(len(a['RIGD'][i]['ITEMS'])):
                        itm = a['RIGD'][i]['ITEMS'][j]
                        Boundary.RigidLink(int(i),itm['S_NODE'],itm['GROUP_NAME'],itm['ID'],itm['DOF'])
        
        @classmethod
        def delete(cls):
            """
            Deletes all rigid links from the database and resets the class.
            Example:
                ElasticLink.delete()
            """
            cls.clear()
            return MidasAPI("DELETE", "/db/RIGD")
        
        @classmethod
        def clear(cls):
            """
            Deletes all rigid links from the database and resets the class.
            Example:
                ElasticLink.delete()
            """
            cls.links = []
    #---------------------------------------------------------------------------------------------------------------

    class MLFC:

        func = []
        _id = []

        def __init__(self, name:str, type:str='FORCE', symm:bool=True, data:list=[[0,0],[1,1]], id:int=None):
            """
            Force-Deformation Function constructor.

            Parameters:
                name (str): The name for the Force-Deformation Function.
                type (str, optional): Type of function, either "FORCE" or "MOMENT". Defaults to "FORCE".
                symm (bool, optional): Defines if the function is symmetric (True) or unsymmetric (False). Defaults to True.
                data (list[list[float]], optional): A list of [X, Y] coordinate pairs defining the function curve. Required.
                    - For "FORCE" type: X is displacement, Y is force.
                    - For "MOMENT" type: X is rotation in radians, Y is moment.
                    Defaults to [[0,0],[1,1]].
                id (int, optional): The function ID. If not provided, it will be auto-assigned.

            Examples:
                ```python
                # Create a symmetric force vs. displacement function
                Boundary.MLFC(name="MyForceFunction", type="FORCE", symm=True, data=[[0,0], [0.1, 100], [0.2, 150]])

                # Create an unsymmetric moment vs. rotation function with a specific ID
                Boundary.MLFC(name="MyMomentFunction", type="MOMENT", symm=False, data=[[0,0], [0.01, 500], [0.02, 750]], id=5)
                ```
            """
            self.NAME = name
            self.TYPE = type
            self.SYMM = symm
            self.DATA = data

            self.X = [dat[0] for dat in self.DATA]
            self.Y = [dat[1] for dat in self.DATA]

            # Auto-assign ID if not provided
            if id is None:
                if __class__._id == []:
                    self.ID = 1
                else:
                    self.ID = max(__class__._id) + 1
            else:
                self.ID = id

            __class__._id.append(self.ID)
            __class__.func.append(self)
        

        
        @classmethod
        def json(cls):
           
            json = {"Assign": {}}
            for fn in cls.func:
                json["Assign"][fn.ID]={
                    "NAME": fn.NAME,
                    "TYPE": fn.TYPE,
                    "SYMM": fn.SYMM,
                    "FUNC_ID": 0,
                    "ITEMS": []
                }
                for i in range(len(fn.X)):
                    json["Assign"][fn.ID]["ITEMS"].append({"X":fn.X[i],"Y":fn.Y[i]})
            return json
        
        @classmethod
        def create(cls):
            """
            Sends all FUNC data.
            """
            MidasAPI("PUT", "/db/MLFC", cls.json())
        
        @classmethod
        def get(cls):
            """
            Retrieves data.
            """
            return MidasAPI("GET", "/db/MLFC")
        
        @classmethod
        def sync(cls):

            cls.func = []
            cls._id = []
            a = cls.get()
            if a != {'message': ''}:
                for i in a['MLFC'].keys():
                    name = a['MLFC'][i]["NAME"]
                    type = a['MLFC'][i]["TYPE"]
                    symm = a['MLFC'][i]["SYMM"]
                    data = []
                    for j in (a['MLFC'][i]['ITEMS']):
                        data.append([j["X"],j["Y"]])
                    Boundary.MLFC(name,type,symm,data,int(i))
        
        @classmethod
        def delete(cls):
            """
            Deletes all func from the database and resets the class.
            """
            cls.clear()
            return MidasAPI("DELETE", "/db/MLFC")
        
        @classmethod
        def clear(cls):
            """
            Clears all func from Python.
            """
            cls.func = []
            cls._id = []

#--------------------------------------------------------------------------------------------------------------------------------------


    class PointSpring:
        """Create Point Spring Object in Python"""
        springs = []
        
        def __init__(self, 
                    node: int,
                    spring_type: str = "LINEAR",
                    group: str = "",
                    id: int = None,
                    stiffness: list = None,
                    fixed_option: list = None,
                    damping: list = None,
                    direction: str = "Dx+",
                    normal_vector: list = None,
                    function_id: int = 1):
            """
            Point Spring constructor.
            
            Parameters:
                node: Node ID where spring is applied
                spring_type: Type of spring ("LINEAR", "COMP", "TENS", "MULTI")
                group: Group name (default "")
                id: Spring ID (optional, auto-assigned if None)
                stiffness: Spring stiffness values [SDx, SDy, SDz, SRx, SRy, SRz] or single value for COMP/TENS
                fixed_option: Fixed option array [Boolean, 6] for LINEAR type
                damping: Damping values [Cx, Cy, Cz, CRx, CRy, CRz] (if provided, damping is enabled)
                direction: Direction string ("Dx+", "Dx-", "Dy+", "Dy-", "Dz+", "Dz-", "Vector")
                normal_vector: Normal vector [x, y, z] when direction is "Vector"
                function_id: Function ID for MULTI type
            
            Examples:
                # Linear spring
                PointSpring(1, "LINEAR", "Group1", stiffness=[1000, 1000, 1000, 100, 100, 100])
                
                # Compression only spring
                PointSpring(2, "COMP", "Group2", stiffness=5000, direction="Dz+")
                
                # Tension only spring with vector direction
                PointSpring(3, "TENS", "Group3", stiffness=3000, direction="Vector", normal_vector=[0, -1, -1])
                
                # Multi-linear spring
                PointSpring(4, "MULTI", "Group4", direction="Dz+", function_id=1)
            """
            
            # Check if group exists, create if not
            if group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Boundary.json()["Assign"].values()]
                if group in a:
                    chk = 1
                if chk == 0:
                    Group.Boundary(group)
            
            # Validate spring type
            valid_types = ["LINEAR", "COMP", "TENS", "MULTI"]
            if spring_type not in valid_types:
                spring_type = "LINEAR"
            
            self.NODE = node
            self.TYPE = spring_type
            self.GROUP_NAME = group
            
            # Convert direction string to integer
            direction_map = {
                "Dx+": 0, "Dx-": 1, "Dy+": 2, "Dy-": 3, 
                "Dz+": 4, "Dz-": 5, "Vector": 6
            }
            self.DIR = direction_map.get(direction, 0)
            
            # Auto-assign ID if not provided
            if id is None:
                self.ID = len(Boundary.PointSpring.springs) + 1
            else:
                self.ID = id
            
            # Type-specific parameters
            if spring_type == "LINEAR":
                self.SDR = stiffness if stiffness else [0, 0, 0, 0, 0, 0]
                self.F_S = fixed_option if fixed_option else [False] * 6
                # Damping logic: if damping values provided, enable damping
                self.DAMPING = damping is not None and any(d != 0 for d in damping) if damping else False
                self.Cr = damping if damping else [0, 0, 0, 0, 0, 0]
                
            elif spring_type in ["COMP", "TENS"]:
                self.STIFF = stiffness if stiffness else 0
                self.DV = normal_vector if normal_vector else [0, 0, 0]
                
            elif spring_type == "MULTI":
                self.DV = normal_vector if normal_vector else [0, 0, 0]
                self.FUNCTION = function_id
            
            # Add to static list
            Boundary.PointSpring.springs.append(self)
        
        @classmethod
        def json(cls):
            """
            Converts PointSpring data to JSON format for API submission.
            """
            json_data = {"Assign": {}}
            
            for spring in cls.springs:
                spring_data = {
                    "ID": spring.ID,
                    "TYPE": spring.TYPE,
                    "GROUP_NAME": spring.GROUP_NAME
                }
                
                # Add type-specific parameters
                if spring.TYPE == "LINEAR":
                    spring_data["SDR"] = spring.SDR
                    spring_data["F_S"] = spring.F_S
                    spring_data["DAMPING"] = spring.DAMPING
                    if spring.DAMPING:
                        spring_data["Cr"] = spring.Cr
                        
                elif spring.TYPE in ["COMP", "TENS"]:
                    spring_data["STIFF"] = spring.STIFF
                    spring_data["DIR"] = spring.DIR
                    spring_data["DV"] = spring.DV
                    
                elif spring.TYPE == "MULTI":
                    spring_data["DIR"] = spring.DIR
                    spring_data["DV"] = spring.DV
                    spring_data["FUNCTION"] = spring.FUNCTION
                
                json_data["Assign"][spring.NODE] = {"ITEMS": [spring_data]}
            
            return json_data
        
        @classmethod
        def create(cls):
            """
            Sends all PointSpring data
            """
            MidasAPI("PUT", "/db/nspr", cls.json())
        
        @classmethod
        def get(cls):
            """
            Retrieves PointSpring data
            """
            return MidasAPI("GET", "/db/nspr")
        
        @classmethod
        def sync(cls):
            """
            Updates the PointSpring class with data 
            """
            cls.springs = []
            a = cls.get()
            
            if a != {'message': ''}:
                for node_id, node_data in a.get("NSPR", {}).items():
                    for item in node_data.get("ITEMS"):
                        spring_type = item.get("TYPE")
                        group_name = item.get("GROUP_NAME")
                        spring_id = item.get("ID", 1)
                        
                        # Extract type-specific parameters
                        if spring_type == "LINEAR":
                            stiffness = item.get("SDR")
                            fixed_option = item.get("F_S")
                            damping = item.get("Cr") if item.get("DAMPING", False) else None
                            
                            # Convert direction back to string
                            dir_map = {0: "Dx+", 1: "Dx-", 2: "Dy+", 3: "Dy-", 4: "Dz+", 5: "Dz-", 6: "Vector"}
                            direction_str = dir_map.get(0, "Dx+")  # Default for LINEAR
                            
                            Boundary.PointSpring(
                                int(node_id), spring_type, group_name, spring_id,
                                stiffness, fixed_option, damping, direction_str
                            )
                            
                        elif spring_type in ["COMP", "TENS"]:
                            stiffness = item.get("STIFF")
                            direction_int = item.get("DIR")
                            normal_vector = item.get("DV")
                            
                            # Convert direction back to string
                            dir_map = {0: "Dx+", 1: "Dx-", 2: "Dy+", 3: "Dy-", 4: "Dz+", 5: "Dz-", 6: "Vector"}
                            direction_str = dir_map.get(direction_int, "Dx+")
                            
                            Boundary.PointSpring(
                                int(node_id), spring_type, group_name, spring_id,
                                stiffness, None, None, direction_str, normal_vector
                            )
                            
                        elif spring_type == "MULTI":
                            direction_int = item.get("DIR")
                            normal_vector = item.get("DV")
                            function_id = item.get("FUNCTION")
                            
                            # Convert direction back to string
                            dir_map = {0: "Dx+", 1: "Dx-", 2: "Dy+", 3: "Dy-", 4: "Dz+", 5: "Dz-", 6: "Vector"}
                            direction_str = dir_map.get(direction_int, "Dx+")
                            
                            Boundary.PointSpring(
                                int(node_id), spring_type, group_name, spring_id,
                                None, None, None, direction_str, normal_vector, function_id
                            )
        
        @classmethod
        def delete(cls):
            """
            Deletes all point springs from the database and resets the class.
            """
            cls.clear()
            return MidasAPI("DELETE", "/db/nspr")
        
        @classmethod
        def clear(cls):
            """
            Deletes all point springs from the database and resets the class.
            """
            cls.springs = []


    #--------------------------------  General Spring Type Definition  --------------------------------------------------

    class GeneralSpringType:
        """Creates general spring type definitions and converts to JSON format.
        Example: Boundary.GeneralSpringType("GS_Type1", stiffness=[1,0,0,0,0,0,...], use_stiffness=True)
        """
        data = []
        ids = []

        def __init__(self, name: str, stiffness: list = None, mass: list = None, damping: list = None,
                     use_stiffness: bool = False, use_mass: bool = False, use_damping: bool = False, id=None):
            """
            General Spring Type constructor.

            Parameters:
                name (str): General spring name (Required)
                stiffness (list, optional): Stiffness matrix - 21 values for 6x6 symmetric matrix. Defaults to zeros.
                mass (list, optional): Mass matrix - 21 values for 6x6 symmetric matrix. Defaults to zeros.
                damping (list, optional): Damping matrix - 21 values for 6x6 symmetric matrix. Defaults to zeros.
                use_stiffness (bool, optional): Enable stiffness matrix. Defaults to False
                use_mass (bool, optional): Enable mass matrix. Defaults to False
                use_damping (bool, optional): Enable damping matrix. Defaults to False
                id (int, optional): Spring type ID. Defaults to auto-generated

            Matrix Index Mapping (21 values for 6x6 symmetric matrix):
                Index 0-5: Diagonal (1,1), (2,2), (3,3), (4,4), (5,5), (6,6)
                Index 6-10: Row 1 off-diagonal (1,2), (1,3), (1,4), (1,5), (1,6)
                Index 11-14: Row 2 off-diagonal (2,3), (2,4), (2,5), (2,6)
                Index 15-17: Row 3 off-diagonal (3,4), (3,5), (3,6)
                Index 18-19: Row 4 off-diagonal (4,5), (4,6)
                Index 20: Row 5 off-diagonal (5,6)

            Examples:
                # Create a simple stiffness-only general spring type
                Boundary.GeneralSpringType("GS_Stiff", stiffness=[1000]*21, use_stiffness=True)

                # Create with all matrices enabled
                Boundary.GeneralSpringType("GS_Full", stiffness=[1000]*21, mass=[100]*21, damping=[10]*21,
                                           use_stiffness=True, use_mass=True, use_damping=True)
            """

            # Initialize matrices with 21 zeros if not provided
            if stiffness is None:
                stiffness = [0] * 21
            if mass is None:
                mass = [0] * 21
            if damping is None:
                damping = [0] * 21

            # Ensure matrices have exactly 21 values
            if len(stiffness) < 21:
                stiffness = stiffness + [0] * (21 - len(stiffness))
            if len(mass) < 21:
                mass = mass + [0] * (21 - len(mass))
            if len(damping) < 21:
                damping = damping + [0] * (21 - len(damping))

            self.NAME = name
            self.SPRING = stiffness[:21]
            self.MASS = mass[:21]
            self.DAMPING = damping[:21]
            self.OPT_STIFFNESS = use_stiffness
            self.OPT_MASS = use_mass
            self.OPT_DAMPING = use_damping

            # ID management
            if id is None:
                if Boundary.GeneralSpringType.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Boundary.GeneralSpringType.ids) + 1
            else:
                self.ID = id

            Boundary.GeneralSpringType.ids.append(self.ID)
            Boundary.GeneralSpringType.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for gs in cls.data:
                item_data = {
                    "NAME": gs.NAME,
                    "OPT_STIFFNESS": gs.OPT_STIFFNESS,
                    "OPT_MASS": gs.OPT_MASS,
                    "OPT_DAMPING": gs.OPT_DAMPING
                }
                if gs.OPT_STIFFNESS:
                    item_data["SPRING"] = gs.SPRING
                if gs.OPT_MASS:
                    item_data["MASS"] = gs.MASS
                if gs.OPT_DAMPING:
                    item_data["DAMPING"] = gs.DAMPING

                json_data["Assign"][gs.ID] = item_data
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/GSTP", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/GSTP")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/GSTP")

        @classmethod
        def clear(cls):
            cls.data = []
            cls.ids = []

        @classmethod
        def sync(cls):
            cls.data = []
            cls.ids = []
            a = cls.get()
            if a != {'message': ''}:
                for gs_id, gs_data in a.get('GSTP', {}).items():
                    Boundary.GeneralSpringType(
                        gs_data.get('NAME', ''),
                        gs_data.get('SPRING', [0] * 21),
                        gs_data.get('MASS', [0] * 21),
                        gs_data.get('DAMPING', [0] * 21),
                        gs_data.get('OPT_STIFFNESS', False),
                        gs_data.get('OPT_MASS', False),
                        gs_data.get('OPT_DAMPING', False),
                        int(gs_id)
                    )


    #--------------------------------  General Spring Assignment  --------------------------------------------------

    class GeneralSpring:
        """Assigns general spring supports to nodes and converts to JSON format.
        Example: Boundary.GeneralSpring(14, "GS_Stiff", group="Service")
        """
        data = []
        ids = []

        def __init__(self, node: int, type_name: str, group: str = "", id=None):
            """
            General Spring Assignment constructor.

            Parameters:
                node (int): Node ID where general spring is applied (Required)
                type_name (str): Name of predefined general spring type (Required)
                group (str, optional): Boundary group name. Defaults to ""
                id (int, optional): Assignment ID. Defaults to auto-generated

            Examples:
                # Assign a general spring type to a node
                Boundary.GeneralSpring(14, "GS_Stiff")

                # Assign with a boundary group
                Boundary.GeneralSpring(14, "GS_Stiff", group="Service")
            """

            # Check if group exists, create if not
            if group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Boundary.json()["Assign"].values()]
                if group in a:
                    chk = 1
                if chk == 0:
                    Group.Boundary(group)

            self.NODE = node
            self.TYPE_NAME = type_name
            self.GROUP_NAME = group

            # ID management
            if id is None:
                if Boundary.GeneralSpring.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Boundary.GeneralSpring.ids) + 1
            else:
                self.ID = id

            Boundary.GeneralSpring.ids.append(self.ID)
            Boundary.GeneralSpring.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for gs in cls.data:
                if gs.NODE not in json_data["Assign"]:
                    json_data["Assign"][gs.NODE] = {"ITEMS": []}

                json_data["Assign"][gs.NODE]["ITEMS"].append({
                    "ID": gs.ID,
                    "GROUP_NAME": gs.GROUP_NAME,
                    "TYPE_NAME": gs.TYPE_NAME
                })
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/GSPR", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/GSPR")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/GSPR")

        @classmethod
        def clear(cls):
            cls.data = []
            cls.ids = []

        @classmethod
        def sync(cls):
            cls.data = []
            cls.ids = []
            a = cls.get()
            if a != {'message': ''}:
                for node_id, node_data in a.get('GSPR', {}).items():
                    for item in node_data.get('ITEMS', []):
                        Boundary.GeneralSpring(
                            int(node_id),
                            item.get('TYPE_NAME', ''),
                            item.get('GROUP_NAME', ''),
                            item.get('ID', 1)
                        )


    #--------------------------------  Surface Spring (Operation Endpoint)  --------------------------------------------------

    class SurfaceSpring:
        """Creates surface springs that are converted to point springs or elastic links.
        This is an operation endpoint (/ope/SSPS) - POST only, no GET/DELETE/sync.
        Example: Boundary.SurfaceSpring.to_point_spring([1,2,3], "PLANAR", "LINEAR", stiffness=[1000,2000,3000])
        """

        @staticmethod
        def to_point_spring(elements: list, element_type: str, boundary_type: str,
                           group: str = "", face: int = None, width: float = None,
                           stiffness: list = None, subgrade: float = None,
                           direction: int = 0, phi: float = None,
                           damping: bool = False, damp_values: list = None):
            """
            Converts surface spring to point springs.

            Parameters:
                elements (list): List of element IDs (Required)
                element_type (str): Element type - "FRAME", "PLANAR", "SOLID_FACE", "SOLID_NODE" (Required)
                boundary_type (str): Boundary type - "LINEAR", "COMP", "TENS", "MULTI" (Required)
                group (str, optional): Boundary group name. Defaults to ""
                face (int, optional): Face number 1-6 for SOLID_FACE type. Defaults to None
                width (float, optional): Width for FRAME type. Defaults to None
                stiffness (list, optional): Stiffness [Kx, Ky, Kz] for LINEAR/MULTI types. Defaults to None
                subgrade (float, optional): Modulus of subgrade reaction for COMP/TENS types. Defaults to None
                direction (int, optional): Direction 0-7 (0=Normal+, 1=Normal-, 2-7=UCS directions). Defaults to 0
                phi (float, optional): Limit strength for MULTI type. Defaults to None
                damping (bool, optional): Enable damping. Defaults to False
                damp_values (list, optional): Damping values [Cx, Cy, Cz]. Defaults to None

            Examples:
                # Linear point spring on planar elements
                Boundary.SurfaceSpring.to_point_spring([1,2,3], "PLANAR", "LINEAR",
                    stiffness=[1000, 2000, 3000], damping=True, damp_values=[1, 2, 3])

                # Compression-only spring on solid face
                Boundary.SurfaceSpring.to_point_spring([71,72,73], "SOLID_FACE", "COMP",
                    face=1, direction=0, subgrade=500)

                # Frame elements with width
                Boundary.SurfaceSpring.to_point_spring([61,62,63], "FRAME", "LINEAR",
                    width=10, stiffness=[1000, 2000, 3000])
            """

            # Validate element type
            if element_type not in ("FRAME", "PLANAR", "SOLID_FACE", "SOLID_NODE"):
                element_type = "PLANAR"

            # Validate boundary type
            if boundary_type not in ("LINEAR", "COMP", "TENS", "MULTI"):
                boundary_type = "LINEAR"

            # Build the JSON payload
            argument = {
                "CONVERT_TO": "POINT_SPRING",
                "GROUP_NAME": group,
                "NODE_ELEMS": {"KEYS": elements},
                "ELEMENT": {"TYPE": element_type},
                "BOUNDARY": {"TYPE": boundary_type}
            }

            # Add element type-specific parameters
            if element_type == "FRAME" and width is not None:
                argument["ELEMENT"]["WIDTH"] = width
            if element_type == "SOLID_FACE" and face is not None:
                argument["ELEMENT"]["FACE"] = face

            # Add boundary type-specific parameters
            if boundary_type == "LINEAR":
                if stiffness:
                    argument["BOUNDARY"]["STIFF"] = stiffness
                argument["BOUNDARY"]["bDAMP"] = damping
                if damping and damp_values:
                    argument["BOUNDARY"]["DAMP"] = damp_values

            elif boundary_type in ("COMP", "TENS"):
                argument["BOUNDARY"]["DIR"] = direction
                if subgrade is not None:
                    argument["BOUNDARY"]["SUBGRADE"] = subgrade

            elif boundary_type == "MULTI":
                if stiffness:
                    argument["BOUNDARY"]["STIFF"] = stiffness
                if phi is not None:
                    argument["BOUNDARY"]["PHU"] = phi
                argument["BOUNDARY"]["bDAMP"] = damping
                if damping and damp_values:
                    argument["BOUNDARY"]["DAMP"] = damp_values

            return MidasAPI("POST", "/ope/SSPS", {"Argument": argument})

        @staticmethod
        def to_elastic_link(elements: list, element_type: str, boundary_type: str,
                           direction: int, subgrade: float, length: float,
                           group: str = "", face: int = None, width: float = None,
                           phi: float = None):
            """
            Converts surface spring to elastic links.

            Parameters:
                elements (list): List of element IDs (Required)
                element_type (str): Element type - "FRAME", "PLANAR", "SOLID_FACE", "SOLID_NODE" (Required)
                boundary_type (str): Boundary type - "LINEAR", "COMP", "TENS", "MULTI" (Required)
                direction (int): Direction 0-7 (0=Normal+, 1=Normal-, 2-7=UCS directions) (Required)
                subgrade (float): Modulus of subgrade reaction (Required)
                length (float): Length of elastic link (Required)
                group (str, optional): Boundary group name. Defaults to ""
                face (int, optional): Face number 1-6 for SOLID_FACE type. Defaults to None
                width (float, optional): Width for FRAME type. Defaults to None
                phi (float, optional): Limit strength for MULTI type. Defaults to None

            Examples:
                # Linear elastic link on frame elements
                Boundary.SurfaceSpring.to_elastic_link([61,62,63], "FRAME", "LINEAR",
                    direction=7, subgrade=5000, length=0.5, width=10)

                # Compression-only elastic link on planar elements
                Boundary.SurfaceSpring.to_elastic_link([1,2,3], "PLANAR", "COMP",
                    direction=7, subgrade=5000, length=0.5)

                # Multi-linear elastic link on solid face
                Boundary.SurfaceSpring.to_elastic_link([71,72,73], "SOLID_FACE", "MULTI",
                    direction=7, subgrade=5000, length=0.5, phi=500, face=1)
            """

            # Validate element type
            if element_type not in ("FRAME", "PLANAR", "SOLID_FACE", "SOLID_NODE"):
                element_type = "PLANAR"

            # Validate boundary type
            if boundary_type not in ("LINEAR", "COMP", "TENS", "MULTI"):
                boundary_type = "LINEAR"

            # Build the JSON payload
            argument = {
                "CONVERT_TO": "ELASTIC_LINK",
                "GROUP_NAME": group,
                "NODE_ELEMS": {"KEYS": elements},
                "ELEMENT": {"TYPE": element_type},
                "BOUNDARY": {
                    "TYPE": boundary_type,
                    "DIR": direction,
                    "SUBGRADE": subgrade,
                    "LENGTH": length
                }
            }

            # Add element type-specific parameters
            if element_type == "FRAME" and width is not None:
                argument["ELEMENT"]["WIDTH"] = width
            if element_type == "SOLID_FACE" and face is not None:
                argument["ELEMENT"]["FACE"] = face

            # Add MULTI-specific parameter
            if boundary_type == "MULTI" and phi is not None:
                argument["BOUNDARY"]["PHU"] = phi

            return MidasAPI("POST", "/ope/SSPS", {"Argument": argument})