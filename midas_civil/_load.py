from ._mapi import MidasAPI
from ._group import Group
from ._element import elemByID
import numpy as np


# -----  Extend for list of nodes/elems -----

def _ADD_NodalLoad(self):
    if isinstance(self.NODE,int):
        Load.Nodal.data.append(self)
    elif isinstance(self.NODE,list):
        for nID in self.NODE:
            Load.Nodal(nID,self.LCN,self.LDGR,self.FX,self.FY,self.FZ,self.MX,self.MY,self.MZ,self.ID)


def _ADD_BeamLoad(self):
    if isinstance(self.ELEMENT,int):
        Load.Beam.data.append(self)
    elif isinstance(self.ELEMENT,list):
        for eID in self.ELEMENT:
            Load.Beam(eID,self.LCN,self.LDGR,self.VALUE,self.DIRECTION,self.ID,self.D,self.P,self.CMD,self.TYPE,self.USE_ECCEN,self.USE_PROJECTION,
                      self.ECCEN_DIR,self.ECCEN_TYPE,self.IECC,self.JECC,self.USE_H,self.I_H,self.J_H)



#11 Class to define Load Cases:
class Load_Case:
    """Type symbol (Refer Static Load Case section in the Onine API Manual, Load Case names.  
    \nSample: Load_Case("USER", "Case 1", "Case 2", ..., "Case n")"""
    maxID = 0
    maxNO = 0
    cases = []
    types = ["USER", "D", "DC", "DW", "DD", "EP", "EANN", "EANC", "EAMN", "EAMC", "EPNN", "EPNC", "EPMN", "EPMC", "EH", "EV", "ES", "EL", "LS", "LSC", 
            "L", "LC", "LP", "IL", "ILP", "CF", "BRK", "BK", "CRL", "PS", "B", "WP", "FP", "SF", "WPR", "W", "WL", "STL", "CR", "SH", "T", "TPG", "CO",
            "CT", "CV", "E", "FR", "IP", "CS", "ER", "RS", "GE", "LR", "S", "R", "LF", "RF", "GD", "SHV", "DRL", "WA", "WT", "EVT", "EEP", "EX", "I", "EE"]
    def __init__(self, type, *name):
        self.TYPE = type
        self.NAME = name
        self.ID = []
        self.NO = []
        for i in range(len(self.NAME)):
            if Load_Case.cases == []: 
                self.ID.append(i+1)
                self.NO.append(i+1)
            if Load_Case.cases != []: 
                self.ID.append(Load_Case.maxID + i + 1)
                self.NO.append(Load_Case.maxNO + i + 1)
        Load_Case.cases.append(self)
        Load_Case.maxID = max(max(self.ID),Load_Case.maxID)
        Load_Case.maxNO = max(max(self.NO),Load_Case.maxNO)
    
    @classmethod
    def json(cls):
        ng = []
        json = {"Assign":{}}
        for i in cls.cases:
            if i.TYPE in cls.types:
                for j in i.ID:
                    json['Assign'][j] = {
                        "NO": i.NO[i.ID.index(j)],
                        "NAME": i.NAME[i.ID.index(j)],
                        "TYPE": i.TYPE}
            else:
                ng.append(i.TYPE)
        if ng != []: print(f"These load case types are incorrect: {ng}.\nPlease check API Manual.")
        return json
    
    @staticmethod
    def create():
        MidasAPI("PUT","/db/stld",Load_Case.json())
        
    @staticmethod
    def get():
        return MidasAPI("GET","/db/stld")
    
    @staticmethod
    def sync():
        Load_Case.maxID = 0
        Load_Case.maxNO = 0
        a = Load_Case.get()
        if a != {'message': ''}:
            if list(a['STLD'].keys()) != []:
                Load_Case.cases = []
                for j in a['STLD'].keys():
                    lc = Load_Case(a['STLD'][j]['TYPE'], a['STLD'][j]['NAME'])
                    lcID = int(j)
                    lCNO = int(a['STLD'][j]['NO'])
                    lc.ID = [lcID]
                    lc.NO = [lCNO]

                    Load_Case.maxID = max(Load_Case.maxID ,lcID )
                    Load_Case.maxNO = max(Load_Case.maxNO ,lCNO )
    
    @classmethod
    def delete(cls):
        cls.clear()
        return MidasAPI("DELETE","/db/stld")
    
    @classmethod
    def clear(cls):
        cls.cases=[]
#---------------------------------------------------------------------------------------------------------------



class Load:

    @classmethod
    def create(cls):
        if Load_Case.cases!=[]: Load_Case.create()
        if cls.SW.data!=[]: cls.SW.create()
        if cls.Nodal.data!=[]: cls.Nodal.create()
        if cls.Beam.data!=[]: cls.Beam.create()
        if cls.Prestress.data!=[]: cls.Prestress.create()
        if cls.FloorType.data!=[]: cls.FloorType.create()
        if cls.Floor.data!=[]: cls.Floor.create()
        if cls.PressureType.data!=[]: cls.PressureType.create()
        if cls.Pressure.data!=[]: cls.Pressure.create()
        if cls.ResponseSpectrum.data!=[]: cls.ResponseSpectrum.create()
        if cls.TimeHistory.data!=[]: cls.TimeHistory.create()

    @classmethod
    def clear(cls):
        Load_Case.clear()
        cls.SW.clear()
        cls.Nodal.clear()
        cls.Beam.clear()
        cls.Prestress.clear()
        cls.FloorType.clear()
        cls.Floor.clear()
        cls.PressureType.clear()
        cls.Pressure.clear()
        cls.ResponseSpectrum.clear()
        cls.TimeHistory.clear()

    class SW:
        """Load Case Name, direction, Value, Load Group.\n
        Sample: Load_SW("Self-Weight", "Z", -1, "DL")"""
        data = []
        def __init__(self, load_case, dir = "Z", value = -1, load_group = ""):

            chk = 0
            for i in Load_Case.cases:
                if load_case in i.NAME: chk = 1
            if chk == 0: Load_Case("D", load_case)
            
            if load_group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if load_group in a: chk = 1
                if chk == 0: Group.Load(load_group)

            if type(value)==int:
                if dir == "X":
                    fv = [value, 0, 0]
                elif dir == "Y":
                    fv = [0, value, 0]
                else:
                    fv = [0, 0, value]
            elif type(value)==list:
                fv = value
            else: fv = [0,0,-1]


            self.LC = load_case
            self.DIR = dir
            self.FV = fv
            self.LG = load_group
            self.ID = len(Load.SW.data) + 1
            Load.SW.data.append(self)
        
        @classmethod
        def json(cls):
            json = {"Assign":{}}
            for i in cls.data:
                json["Assign"][i.ID] = {
                    "LCNAME": i.LC,
                    "GROUP_NAME": i.LG,
                    "FV": i.FV
                }
            return json
        
        @staticmethod
        def create():
            MidasAPI("PUT","/db/BODF",Load.SW.json())
        
        @staticmethod
        def get():
            return MidasAPI("GET","/db/BODF")
        
        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE","/db/BODF")

        @classmethod
        def clear(cls):
            cls.data=[]
        
        @staticmethod
        def sync():
            a = Load.SW.get()
            if a != {'message': ''}:
                for i in list(a['BODF'].keys()):
                    if a['BODF'][i]['FV'][0] != 0:
                        di = "X"
                        va = a['BODF'][i]['FV'][0]
                    elif a['BODF'][i]['FV'][1] != 0:
                        di = "Y"
                        va = a['BODF'][i]['FV'][1]
                    else:
                        di = "Z"
                        va = a['BODF'][i]['FV'][2]
                    Load.SW(a['BODF'][i]['LCNAME'], di, va, a['BODF'][i]['GROUP_NAME'])
    
    
    #--------------------------------   NODAL LOADS  ------------------------------------------------------------

    #18 Class to add Nodal Loads:
    class Nodal:
        """Creates node loads and converts to JSON format.
        Example: Load_Node(101, "LC1", "Group1", FZ = 10)
        """
        data = []
        def __init__(self, node, load_case, load_group = "", FX:float = 0, FY:float = 0, FZ:float= 0, MX:float =0, MY:float =0, MZ:float=0, id = ""):


            chk = 0
            for i in Load_Case.cases:
                if load_case in i.NAME: chk = 1
            if chk == 0: Load_Case("D", load_case)
            if load_group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if load_group in a: chk = 1
                if chk == 0: Group.Load(load_group)


            self.NODE = node
            self.LCN = load_case
            self.LDGR = load_group
            self.FX = FX
            self.FY = FY
            self.FZ = FZ
            self.MX = MX
            self.MY = MY
            self.MZ = MZ
            if id == "": id = len(Load.Nodal.data) + 1
            self.ID = id

            _ADD_NodalLoad(self)
            # Load.Nodal.data.append(self)
        
        @classmethod
        def json(cls):
            json = {"Assign": {}}
            for i in cls.data:
                if i.NODE not in list(json["Assign"].keys()):
                    json["Assign"][i.NODE] = {"ITEMS": []}

                json["Assign"][i.NODE]["ITEMS"].append({
                    "ID": i.ID,
                    "LCNAME": i.LCN,
                    "GROUP_NAME": i.LDGR,
                    "FX": i.FX,
                    "FY": i.FY,
                    "FZ": i.FZ,
                    "MX": i.MX,
                    "MY": i.MY,
                    "MZ": i.MZ
                })
            return json
        
        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/CNLD",cls.json())
        
        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/CNLD")
        
        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/CNLD")
        
        @classmethod
        def clear(cls):
            cls.data=[]
        
        @classmethod
        def sync(cls):
            cls.data = []
            a = cls.get()
            if a != {'message': ''}:
                for i in a['CNLD'].keys():
                    for j in range(len(a['CNLD'][i]['ITEMS'])):
                        Load.Nodal(int(i),a['CNLD'][i]['ITEMS'][j]['LCNAME'], a['CNLD'][i]['ITEMS'][j]['GROUP_NAME'], 
                            a['CNLD'][i]['ITEMS'][j]['FX'], a['CNLD'][i]['ITEMS'][j]['FY'], a['CNLD'][i]['ITEMS'][j]['FZ'], 
                            a['CNLD'][i]['ITEMS'][j]['MX'], a['CNLD'][i]['ITEMS'][j]['MY'], a['CNLD'][i]['ITEMS'][j]['MZ'],
                            a['CNLD'][i]['ITEMS'][j]['ID'])
    #---------------------------------------------------------------------------------------------------------------

    #19 Class to define Beam Loads:
    class Beam:
        data = []
        def __init__(self, element, load_case: str, load_group: str = "", value: float=0, direction: str = "GZ",
            id = "", D = [0, 1, 0, 0], P = [0, 0, 0, 0], cmd = "BEAM", typ = "UNILOAD", use_ecc = False, use_proj = False,
            eccn_dir = "LY", eccn_type = 1, ieccn = 0, jeccn = 0, adnl_h = False, adnl_h_i = 0, adnl_h_j = 0): 
            """
            element: Element Number 
            load_case (str): Load case name
            load_group (str, optional): Load group name. Defaults to ""
            value (float): Load value
            direction (str): Load direction (e.g., "GX", "GY", "GZ", "LX", "LY", "LZ"). Defaults to "GZ"
            id (str, optional): Load ID. Defaults to auto-generated
            D: Relative distance (list with 4 values, optional) based on length of element. Defaults to [0, 1, 0, 0]
            P: Magnitude of UDL at corresponding position of D (list with 4 values, optional). Defaults to [value, value, 0, 0]
            cmd: Load command (e.g., "BEAM", "LINE", "TYPICAL")
            typ: Load type (e.g., "CONLOAD", "CONMOMENT", "UNITLOAD", "UNIMOMENT", "PRESSURE")
            use_ecc: Use eccentricity (True or False). Defaults to False.
            use_proj: Use projection (True or False). Defaults to False.
            eccn_dir: Eccentricity direction (e.g., "GX", "GY", "GZ", "LX", "LY", "LZ"). Defaults to "LZ"
            eccn_type: Eccentricity from offset (1) or centroid (0). Defaults to 1.
            ieccn, jeccn: Eccentricity values at i-end and j-end of the element
            adnl_h: Consider additional H when applying pressure on beam (True or False). Defaults to False.
            adnl_h_i, adnl_h_j: Additional H values at i-end and j-end of the beam.  Defaults to 0.\n
            Example:
            - Load_Beam(115, "UDL_Case", "", -50.0, "GZ")  # No eccentricity
            - Load_Beam(115, "UDL_Case", "", -50.0, "GZ", ieccn=2.5)  # With eccentricity
            """

            chk = 0
            for i in Load_Case.cases:
                if load_case in i.NAME: chk = 1
            if chk == 0: Load_Case("D", load_case)
            if load_group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if load_group in a: chk = 1
                if chk == 0: Group.Load(load_group)



            D = (D + [0] * 4)[:4]
            P = (P + [0] * 4)[:4]
            if P == [0, 0, 0, 0]: P = [value, value, 0, 0]
            if eccn_type not in (0, 1):
                eccn_type = 1
            if direction not in ("GX", "GY", "GZ", "LX", "LY", "LZ"): direction = "GZ"
            if eccn_dir not in ("GX", "GY", "GZ", "LX", "LY", "LZ"): eccn_dir = "LY"
            if cmd not in ("BEAM", "LINE", "TYPICAL"): cmd = "BEAM"
            if typ not in ("CONLOAD", "CONMOMENT", "UNILOAD", "UNIMOMENT","PRESSURE"): typ = "UNILOAD"
            if use_ecc == False:
                if ieccn != 0 or jeccn != 0: use_ecc = True
            self.ELEMENT = element
            self.LCN = load_case
            self.LDGR = load_group
            self.VALUE = value
            self.DIRECTION = direction
            self.CMD = cmd
            self.TYPE = typ
            self.USE_PROJECTION = use_proj
            self.USE_ECCEN = use_ecc
            self.ECCEN_TYPE = eccn_type
            self.ECCEN_DIR = eccn_dir
            self.IECC = ieccn
            if jeccn == 0:
                self.JECC = 0
                self.USE_JECC = False
            else:
                self.JECC = jeccn
                self.USE_JECC = True
            self.D = D
            self.P = P
            self.USE_H = adnl_h
            self.I_H = adnl_h_i
            if adnl_h == 0:
                self.USE_JH = False
                self.J_H = 0
            else:
                self.USE_JH = True
                self.J_H = adnl_h_j
            
            if id == "":
                id = len(Load.Beam.data) + 1
            self.ID = id
            _ADD_BeamLoad(self)
            # Load.Beam.data.append(self)
        
        @classmethod
        def json(cls):
            json = {"Assign": {}}
            for i in cls.data:
                item_data = {
                    "ID": i.ID,
                    "LCNAME": i.LCN,
                    "GROUP_NAME": i.LDGR,
                    "CMD": i.CMD,
                    "TYPE": i.TYPE,
                    "DIRECTION": i.DIRECTION,
                    "USE_PROJECTION": i.USE_PROJECTION,
                    "USE_ECCEN": i.USE_ECCEN,
                    "D": i.D,
                    "P": i.P
                }
                if i.USE_ECCEN == True:
                    item_data.update({
                        "ECCEN_TYPE": i.ECCEN_TYPE,
                        "ECCEN_DIR": i.ECCEN_DIR,
                        "I_END": i.IECC,
                        "J_END": i.JECC,
                        "USE_J_END": i.USE_JECC
                    })
                if i.TYPE == "PRESSURE":
                    item_data.update({
                        "USE_ADDITIONAL": i.USE_H,
                        "ADDITIONAL_I_END": i.I_H,
                        "ADDITIONAL_J_END": i.J_H,
                        "USE_ADDITIONAL_J_END": i.J_H
                    })
                if i.ELEMENT not in json["Assign"]:
                    json["Assign"][i.ELEMENT] = {"ITEMS": []}
                json["Assign"][i.ELEMENT]["ITEMS"].append(item_data)
            return json
        
        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/bmld", cls.json())
        
        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/bmld")
        
        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/bmld")
        
        @classmethod
        def clear(cls):
            cls.data=[]
        
        @classmethod
        def sync(cls):
            cls.data = []
            a = cls.get()
            if a != {'message': ''}:
                for i in a['BMLD'].keys():
                    for j in range(len(a['BMLD'][i]['ITEMS'])):
                        if a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'] == True and a['BMLD'][i]['ITEMS'][j]['USE_ADDITIONAL'] == True:
                            Load.Beam(i,a['BMLD'][i]['ITEMS'][j]['LCNAME'], a['BMLD'][i]['ITEMS'][j]['GROUP_NAME'], a['BMLD'][i]['ITEMS'][j]['P'][0],
                                a['BMLD'][i]['ITEMS'][j]['DIRECTION'], a['BMLD'][i]['ITEMS'][j]['ID'], a['BMLD'][i]['ITEMS'][j]['D'], a['BMLD'][i]['ITEMS'][j]['P'],
                                a['BMLD'][i]['ITEMS'][j]['CMD'], a['BMLD'][i]['ITEMS'][j]['TYPE'], a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'], a['BMLD'][i]['ITEMS'][j]['USE_PROJECTION'],
                                a['BMLD'][i]['ITEMS'][j]['ECCEN_DIR'], a['BMLD'][i]['ITEMS'][j]['ECCEN_TYPE'], a['BMLD'][i]['ITEMS'][j]['I_END'], a['BMLD'][i]['ITEMS'][j]['J_END'],
                                a['BMLD'][i]['ITEMS'][j]['USE_ADDITIONAL'], a['BMLD'][i]['ITEMS'][j]['ADDITIONAL_I_END'], a['BMLD'][i]['ITEMS'][j]['ADDITIONAL_J_END'])
                        elif a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'] == False and a['BMLD'][i]['ITEMS'][j]['USE_ADDITIONAL'] == True:
                            Load.Beam(i,a['BMLD'][i]['ITEMS'][j]['LCNAME'], a['BMLD'][i]['ITEMS'][j]['GROUP_NAME'], a['BMLD'][i]['ITEMS'][j]['P'][0],
                                a['BMLD'][i]['ITEMS'][j]['DIRECTION'], a['BMLD'][i]['ITEMS'][j]['ID'], a['BMLD'][i]['ITEMS'][j]['D'], a['BMLD'][i]['ITEMS'][j]['P'],
                                a['BMLD'][i]['ITEMS'][j]['CMD'], a['BMLD'][i]['ITEMS'][j]['TYPE'], a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'], a['BMLD'][i]['ITEMS'][j]['USE_PROJECTION'],
                                adnl_h = a['BMLD'][i]['ITEMS'][j]['USE_ADDITIONAL'], adnl_h_i = a['BMLD'][i]['ITEMS'][j]['ADDITIONAL_I_END'], adnl_h_j = a['BMLD'][i]['ITEMS'][j]['ADDITIONAL_J_END'])
                        elif a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'] == True and a['BMLD'][i]['ITEMS'][j]['USE_ADDITIONAL'] == False:
                            Load.Beam(i,a['BMLD'][i]['ITEMS'][j]['LCNAME'], a['BMLD'][i]['ITEMS'][j]['GROUP_NAME'], a['BMLD'][i]['ITEMS'][j]['P'][0],
                                a['BMLD'][i]['ITEMS'][j]['DIRECTION'], a['BMLD'][i]['ITEMS'][j]['ID'], a['BMLD'][i]['ITEMS'][j]['D'], a['BMLD'][i]['ITEMS'][j]['P'],
                                a['BMLD'][i]['ITEMS'][j]['CMD'], a['BMLD'][i]['ITEMS'][j]['TYPE'], a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'], a['BMLD'][i]['ITEMS'][j]['USE_PROJECTION'],
                                a['BMLD'][i]['ITEMS'][j]['ECCEN_DIR'], a['BMLD'][i]['ITEMS'][j]['ECCEN_TYPE'], a['BMLD'][i]['ITEMS'][j]['I_END'], a['BMLD'][i]['ITEMS'][j]['J_END'])
                        else:
                            Load.Beam(i,a['BMLD'][i]['ITEMS'][j]['LCNAME'], a['BMLD'][i]['ITEMS'][j]['GROUP_NAME'],a['BMLD'][i]['ITEMS'][j]['P'][0],
                                a['BMLD'][i]['ITEMS'][j]['DIRECTION'], a['BMLD'][i]['ITEMS'][j]['ID'], a['BMLD'][i]['ITEMS'][j]['D'], a['BMLD'][i]['ITEMS'][j]['P'],
                                a['BMLD'][i]['ITEMS'][j]['CMD'], a['BMLD'][i]['ITEMS'][j]['TYPE'], a['BMLD'][i]['ITEMS'][j]['USE_ECCEN'], a['BMLD'][i]['ITEMS'][j]['USE_PROJECTION'])
  
  
    #--------------------------------  Load to Mass  ------------------------------------------------------------

    #20 Class to add Load to Mass:
    class LoadToMass:
        """
        Creates load-to-mass conversion entries and converts them to JSON format.

        Example:
            Load.LoadToMass("Z", ["DL", "LL"], [1.0, 0.5])

        Args:
            dir (str): 
                Mass Direction - "X", "Y", "Z", "XY", "YZ", "XZ", "XYZ".
                If invalid, defaults to "XYZ".
            load_case (list | str): 
                List of load case names or a single case name as string.
            load_factor (list | float, optional): 
                List of scale factors corresponding to `load_case`.
                If None or shorter than `load_case`, remaining factors default to 1.0.
            nodal_load (bool, optional): 
                Include nodal loads. Defaults to True.
            beam_load (bool, optional): 
                Include beam loads. Defaults to True.
            floor_load (bool, optional): 
                Include floor loads. Defaults to True.
            pressure (bool, optional): 
                Include pressure loads. Defaults to True.
            gravity (float, optional): 
                Gravity acceleration. Defaults to 9.806.
        """
        data = []
        
        def __init__(self, dir, load_case, load_factor=None, nodal_load=True, beam_load=True, 
                    floor_load=True, pressure=True, gravity=9.806):

            valid_directions = ["X", "Y", "Z", "XY", "YZ", "XZ", "XYZ"]
            if dir not in valid_directions:
                dir = "XYZ"
                
            if not isinstance(load_case, list):
                load_case = [load_case]
                
            if load_factor is None:
                load_factor = [1.0] * len(load_case)
            elif not isinstance(load_factor, list):
                load_factor = [load_factor]
                
            while len(load_factor) < len(load_case):
                load_factor.append(1.0)
                
            for case in load_case:
                chk = 0
                for i in Load_Case.cases:
                    if case in i.NAME:
                        chk = 1
                if chk == 0:
                    print(f"Warning: Load case '{case}' does not exist!")
            
            self.DIR = dir
            self.LOAD_CASE = load_case
            self.LOAD_FACTOR = load_factor
            self.NODAL = nodal_load
            self.BEAM = beam_load
            self.FLOOR = floor_load
            self.PRESSURE = pressure
            self.GRAVITY = gravity
            
            Load.LoadToMass.data.append(self)
        
        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            
            for idx, load_obj in enumerate(cls.data, start=1):
                vlc_array = []
                for i, case_name in enumerate(load_obj.LOAD_CASE):
                    vlc_array.append({
                        "LCNAME": case_name,
                        "FACTOR": load_obj.LOAD_FACTOR[i]
                    })
                
                json_data["Assign"][str(idx)] = {
                    "DIR": load_obj.DIR,
                    "bNODAL": load_obj.NODAL,
                    "bBEAM": load_obj.BEAM, 
                    "bFLOOR": load_obj.FLOOR,
                    "bPRES": load_obj.PRESSURE,
                    "GRAV": load_obj.GRAVITY,
                    "vLC": vlc_array
                }
            
            return json_data
        
        @classmethod
        def create(cls):
            return MidasAPI("PUT", "/db/ltom", cls.json())
        
        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/ltom")
        
        @classmethod
        def delete(cls):
            cls.data = []
            return MidasAPI("DELETE", "/db/ltom")
        
        @classmethod
        def sync(cls):
            cls.data = []
            response = cls.get()
            
            if response != {'message': ''}:
                for key, item_data in response.get('LTOM', {}).items():
                    load_cases = []
                    load_factors = []
                    
                    for lc_item in item_data.get('vLC', []):
                        load_cases.append(lc_item.get('LCNAME'))
                        load_factors.append(lc_item.get('FACTOR'))
                    
                    Load.LoadToMass(
                        dir=item_data.get('DIR'),
                        load_case=load_cases,
                        load_factor=load_factors,
                        nodal_load=item_data.get('bNODAL'),
                        beam_load=item_data.get('bBEAM'),
                        floor_load=item_data.get('bFLOOR'),
                        pressure=item_data.get('bPRES'),
                        gravity=item_data.get('GRAV')
                    )


    #-----------------------------------------------------------NodalMass-----------------
    #21NodalMass

    class NodalMass:
        """Creates nodal mass and converts to JSON format.
        Example: NodalMass(1, 1.5, 2.0, 3.0, 0.1, 0.2, 0.3)
        """
        data = []

        def __init__(self, node_id, mX, mY=0, mZ=0, rmX=0, rmY=0, rmZ=0):
            """
            node_id (int): Node ID where the mass is applied (Required)
            mX (float): Translational Lumped Mass in GCS X-direction (Required)
            mY (float): Translational Lumped Mass in GCS Y-direction. Defaults to 0
            mZ (float): Translational Lumped Mass in GCS Z-direction. Defaults to 0
            rmX (float): Rotational Mass Moment of Inertia about GCS X-axis. Defaults to 0
            rmY (float): Rotational Mass Moment of Inertia about GCS Y-axis. Defaults to 0
            rmZ (float): Rotational Mass Moment of Inertia about GCS Z-axis. Defaults to 0
            """
            self.NODE_ID = node_id
            self.MX = mX
            self.MY = mY
            self.MZ = mZ
            self.RMX = rmX
            self.RMY = rmY
            self.RMZ = rmZ
            
            Load.NodalMass.data.append(self)
        
        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            
            for mass_obj in cls.data:
                json_data["Assign"][mass_obj.NODE_ID] = {
                    "mX": mass_obj.MX,
                    "mY": mass_obj.MY,
                    "mZ": mass_obj.MZ,
                    "rmX": mass_obj.RMX,
                    "rmY": mass_obj.RMY,
                    "rmZ": mass_obj.RMZ
                }
            
            return json_data
        
        @classmethod
        def create(cls):
            return MidasAPI("PUT", "/db/nmas", cls.json())
        
        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/nmas")
        
        @classmethod
        def delete(cls):
            cls.data = []
            MidasAPI("DELETE", "/db/nmas")
        
        @classmethod
        def sync(cls):
            cls.data = []
            response = cls.get()
            
            if response and response != {'message': ''}:
                nmas_data = response.get('NMAS', {})
        
                for node_id, item_data in nmas_data.items():
                    Load.NodalMass(
                        node_id=int(node_id),
                        mX=item_data.get('mX'),
                        mY=item_data.get('mY'),
                        mZ=item_data.get('mZ'),
                        rmX=item_data.get('rmX'),
                        rmY=item_data.get('rmY'),
                        rmZ=item_data.get('rmZ')
                    )

#-----------------------------------------------------------Specified Displacement-------------------------------------------------
    class SpDisp:
        """Creates specified displacement loads and converts to JSON format.
        Example: SpDisp(10, "LL", "Group1", [1.5, 1.5, 1.5, 1.5, 0.5, 0.5])
        """
        data = []
        
        def __init__(self, node, load_case, load_group="", values=[0, 0, 0, 0, 0, 0], id=""):
            """
            node (int): Node number (Required)
            load_case (str): Load case name (Required)
            load_group (str, optional): Load group name. Defaults to ""
            values (list): Displacement values [Dx, Dy, Dz, Rx, Ry, Rz]. Defaults to [0, 0, 0, 0, 0, 0]
            id (str, optional): Load ID. Defaults to auto-generated
            """
            
            # Check if load case exists - give warning if not
            chk = 0
            for i in Load_Case.cases:
                if load_case in i.NAME:
                    chk = 1
            if chk == 0:
                print(f"Warning: Load case '{load_case}' does not exist!")
                
            # Check if load group exists and create if specified
            if load_group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if load_group in a:
                    chk = 1
                if chk == 0:
                    print(f"Warning: Load group '{load_group}' does not exist!")
            
            # Ensure values is a list of 6 elements [Dx, Dy, Dz, Rx, Ry, Rz]
            if not isinstance(values, list):
                values = [0, 0, 0, 0, 0, 0]
            
            # Pad or truncate to exactly 6 values
            values = (values + [0] * 6)[:6]
            
            self.NODE = node
            self.LCN = load_case
            self.LDGR = load_group
            self.VALUES = values
            
            if id == "":
                id = len(Load.SpDisp.data) + 1
            self.ID = id
            
            Load.SpDisp.data.append(self)
        
        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            
            for i in cls.data:
                if i.NODE not in list(json_data["Assign"].keys()):
                    json_data["Assign"][i.NODE] = {"ITEMS": []}
                
                # Create VALUES array with OPT_FLAG logic
                values_array = []
                displacement_labels = ["Dx", "Dy", "Dz", "Rx", "Ry", "Rz"]
                
                for idx, value in enumerate(i.VALUES):
                    values_array.append({
                        "OPT_FLAG": value != 0,  # True if value > 0, False if value = 0
                        "DISPLACEMENT": float(value)
                    })
                
                json_data["Assign"][i.NODE]["ITEMS"].append({
                    "ID": i.ID,
                    "LCNAME": i.LCN,
                    "GROUP_NAME": i.LDGR,
                    "VALUES": values_array
                })
                
            return json_data
        
        @classmethod
        def create(cls):
            return MidasAPI("PUT", "/db/sdsp", cls.json())
        
        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/sdsp")
        
        @classmethod
        def delete(cls):
            cls.data = []
            return MidasAPI("DELETE", "/db/sdsp")
        
        @classmethod
        def sync(cls):
            cls.data = []
            response = cls.get()
            
            if response != {'message': ''}:
                for node_key in response['SDSP'].keys():
                    for j in range(len(response['SDSP'][node_key]['ITEMS'])):
                        item = response['SDSP'][node_key]['ITEMS'][j]
                        
                        # Extract displacement values from VALUES array
                        values = []
                        for val_item in item.get('VALUES', []):
                            values.append(val_item.get('DISPLACEMENT', 0))
                        
                        Load.SpDisp(
                            int(node_key),
                            item['LCNAME'],
                            item['GROUP_NAME'],
                            values,
                            item['ID']
                        )
    class Line:
        def __init__(self, element_ids, load_case: str, load_group: str = "", D = [0, 1, 0, 0], P = [0, 0, 0, 0], direction: str = "GZ",
            id = "", typ = "CONLOAD", use_ecc = False, use_proj = False,
            eccn_dir = "LY", eccn_type = 1, ieccn = 0, jeccn = 0, adnl_h = False, adnl_h_i = 0, adnl_h_j = 0) :

            elem_IDS = []
            elem_LEN = []

            for eID in element_ids:
                try: 
                    elm_len = elemByID(eID).LENGTH
                    elem_IDS.append(eID)
                    elem_LEN.append(elm_len)
                    # print(f"ID = {eID} LEN = {elm_len}")
                except: pass
            cum_LEN = np.insert(np.cumsum(elem_LEN),0,0)


            if typ == 'CONLOAD':
                for i in range(len(D)):
                    for q in range(len(cum_LEN)):
                        if D[i] >= 0:
                            if D[i] < cum_LEN[q] :
                                # print(f'LOADING ELEMENT at {D[i]}m = {elem_IDS[q-1]}')
                                rel_loc = (D[i] - cum_LEN[q-1]) / elem_LEN[q-1]
                                # print(f"Relative location = {rel_loc}")
                                Load.Beam(element=elem_IDS[q-1],load_case=load_case,load_group=load_group,D=[rel_loc],P=[P[i]],direction=direction,
                                        id = id, typ = "CONLOAD", use_ecc = use_ecc, use_proj = use_proj,
                                        eccn_dir = eccn_dir, eccn_type = eccn_type, ieccn = ieccn, jeccn = jeccn, adnl_h = adnl_h, adnl_h_i = adnl_h_i, adnl_h_j = adnl_h_j)
                                break 
            
            if typ == 'UNILOAD':
                D = D[:2]
                P = P[:2]
                elms_indx = []
                for i in range(2):
                    for q in range(len(cum_LEN)):
                        if D[i] < cum_LEN[q] :
                            # print(f'LOADING ELEMENT at {D[i]}m = {elem_IDS[q-1]}')
                            elms_indx.append(q-1)
                            # rel_loc = (D[i] - cum_LEN[q-1]) / elem_LEN[q-1]
                            break 
                if len(elms_indx)==1: elms_indx.append(len(cum_LEN)-2)
                # print(f"INDEXs = {elms_indx}")
                # print("-"*10)
                # print(f"INDEXs = {elms_indx}")
                # print("-"*10)
                if elms_indx != []:
                    for i in range(elms_indx[0],elms_indx[1]+1):

                        rel1 = (max(D[0],cum_LEN[i]) - cum_LEN[i]) / elem_LEN[i]
                        rel2 = (min(D[1],cum_LEN[i+1]) - cum_LEN[i]) / elem_LEN[i]

                        p1 = P[0]+(max(D[0],cum_LEN[i])-D[0])*(P[1]-P[0])/(D[1]-D[0])
                        p2 = P[0]+(min(D[1],cum_LEN[i+1])-D[0])*(P[1]-P[0])/(D[1]-D[0])
                        if rel2-rel1 == 0: continue
                        

                        # print(f"Loading ELEM -> {elem_IDS[i]} , D1 = {rel1} , P1 = {p1} | D2 = {rel2} , P2 = {p2}")
                        # Load.Beam(elem_IDS[i],load_case,load_group,D=[rel1,rel2],P=[p1,p2],typ=typ,direction=direction)
                        Load.Beam(element=elem_IDS[i],load_case=load_case,load_group=load_group,D=[rel1,rel2],P=[p1,p2],direction=direction,
                                        id = id, typ = "UNILOAD", use_ecc = use_ecc, use_proj = use_proj,
                                        eccn_dir = eccn_dir, eccn_type = eccn_type, ieccn = ieccn, jeccn = jeccn, adnl_h = adnl_h, adnl_h_i = adnl_h_i, adnl_h_j = adnl_h_j)


    #--------------------------------  Prestress Beam Loads  ------------------------------------------------------------

    class Prestress:
        """Creates prestress beam loads and converts to JSON format.
        Example: Load.Prestress(1101, "PS", 1360, direction=1, dist_i=0.2, dist_m=0.3, dist_j=0.4)
        """
        data = []

        def __init__(self, element, load_case: str, tension: float, load_group: str = "",
                     direction: int = 0, dist_i: float = 0, dist_m: float = 0, dist_j: float = 0, id=""):
            """
            Prestress beam load constructor.

            Parameters:
                element (int): Element number where prestress is applied
                load_case (str): Load case name (Required)
                tension (float): Tension value (Required)
                load_group (str, optional): Load group name. Defaults to ""
                direction (int, optional): Direction - 0=Local y, 1=Local z. Defaults to 0
                dist_i (float, optional): Distance from I-end. Defaults to 0
                dist_m (float, optional): Distance at mid-point. Defaults to 0
                dist_j (float, optional): Distance from J-end. Defaults to 0
                id (str, optional): Load ID. Defaults to auto-generated
            """

            # Check if load case exists, create if not
            chk = 0
            for i in Load_Case.cases:
                if load_case in i.NAME:
                    chk = 1
            if chk == 0:
                Load_Case("PS", load_case)

            # Check if load group exists, create if not
            if load_group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if load_group in a:
                    chk = 1
                if chk == 0:
                    Group.Load(load_group)

            # Validate direction
            if direction not in (0, 1):
                direction = 0

            self.ELEMENT = element
            self.LCN = load_case
            self.LDGR = load_group
            self.TENSION = tension
            self.DIR = direction
            self.DIST_I = dist_i
            self.DIST_M = dist_m
            self.DIST_J = dist_j

            if id == "":
                id = len(Load.Prestress.data) + 1
            self.ID = id

            Load.Prestress.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for i in cls.data:
                if i.ELEMENT not in list(json_data["Assign"].keys()):
                    json_data["Assign"][i.ELEMENT] = {"ITEMS": []}

                json_data["Assign"][i.ELEMENT]["ITEMS"].append({
                    "ID": i.ID,
                    "LCNAME": i.LCN,
                    "GROUP_NAME": i.LDGR,
                    "DIR": i.DIR,
                    "TENSION": i.TENSION,
                    "DISTANCE_I": i.DIST_I,
                    "DISTANCE_M": i.DIST_M,
                    "DISTANCE_J": i.DIST_J
                })
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/PRST", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/PRST")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/PRST")

        @classmethod
        def clear(cls):
            cls.data = []

        @classmethod
        def sync(cls):
            cls.data = []
            a = cls.get()
            if a != {'message': ''}:
                for elem_key in a.get('PRST', {}).keys():
                    for item in a['PRST'][elem_key].get('ITEMS', []):
                        Load.Prestress(
                            int(elem_key),
                            item['LCNAME'],
                            item['TENSION'],
                            item.get('GROUP_NAME', ''),
                            item.get('DIR', 0),
                            item.get('DISTANCE_I', 0),
                            item.get('DISTANCE_M', 0),
                            item.get('DISTANCE_J', 0),
                            item.get('ID', '')
                        )


    #--------------------------------  Floor Load Type Definition  ------------------------------------------------------------

    class FloorType:
        """Defines floor load types.
        Example: Load.FloorType("Floor_DL", [{"load_case": "DC", "floor_load": 10, "sub_beam_weight": True}])
        """
        data = []
        ids = []

        def __init__(self, name: str, items: list, desc: str = "", id=None):
            """
            Floor load type definition constructor.

            Parameters:
                name (str): Floor load type name (Required)
                items (list): List of dicts with keys:
                    - load_case (str): Load case name (Required)
                    - floor_load (float): Floor load value (Required)
                    - sub_beam_weight (bool, optional): Include sub-beam weight. Defaults to False
                desc (str, optional): Description. Defaults to ""
                id (int, optional): Type ID. Defaults to auto-generated
            """

            # Validate load cases in items
            for item in items:
                chk = 0
                for lc in Load_Case.cases:
                    if item.get('load_case') in lc.NAME:
                        chk = 1
                if chk == 0:
                    Load_Case("D", item.get('load_case'))

            self.NAME = name
            self.DESC = desc
            self.ITEMS = items

            # ID management
            if id is None:
                if Load.FloorType.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Load.FloorType.ids) + 1
            else:
                self.ID = id

            Load.FloorType.ids.append(self.ID)
            Load.FloorType.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for ft in cls.data:
                item_list = []
                for item in ft.ITEMS:
                    item_list.append({
                        "LCNAME": item.get('load_case'),
                        "FLOOR_LOAD": item.get('floor_load', 0),
                        "OPT_SUB_BEAM_WEIGHT": item.get('sub_beam_weight', False)
                    })

                json_data["Assign"][ft.ID] = {
                    "NAME": ft.NAME,
                    "DESC": ft.DESC,
                    "ITEM": item_list
                }
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/FBLD", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/FBLD")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/FBLD")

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
                for type_id, type_data in a.get('FBLD', {}).items():
                    items = []
                    for item in type_data.get('ITEM', []):
                        items.append({
                            'load_case': item.get('LCNAME'),
                            'floor_load': item.get('FLOOR_LOAD', 0),
                            'sub_beam_weight': item.get('OPT_SUB_BEAM_WEIGHT', False)
                        })
                    Load.FloorType(
                        type_data.get('NAME'),
                        items,
                        type_data.get('DESC', ''),
                        int(type_id)
                    )


    #--------------------------------  Floor Load Assignment  ------------------------------------------------------------

    class Floor:
        """Assigns floor loads to elements.
        Example: Load.Floor("Floor_DL", [508, 509, 511, 510], dist_type=2, direction="GZ")
        """
        data = []
        ids = []

        def __init__(self, floor_type_name: str, nodes: list, dist_type: int = 2,
                     load_angle: float = 0, sub_beam_num: int = 0, sub_beam_angle: float = 0,
                     unit_self_weight: float = 0, direction: str = "GZ", projection: bool = False,
                     desc: str = "", exclude_inner: bool = False, allow_polygon: bool = False,
                     group: str = "", id=None):
            """
            Floor load assignment constructor.

            Parameters:
                floor_type_name (str): Floor load type name (Required)
                nodes (list): List of node IDs defining loading area (Required)
                dist_type (int, optional): Distribution type - 1=One Way, 2=Two Way,
                    3=Polygon-Centroid, 4=Polygon-Length. Defaults to 2
                load_angle (float, optional): Load angle for One Way distribution. Defaults to 0
                sub_beam_num (int, optional): Number of sub beams. Defaults to 0
                sub_beam_angle (float, optional): Sub beam angle. Defaults to 0
                unit_self_weight (float, optional): Unit self weight. Defaults to 0
                direction (str, optional): Load direction - LX, LY, LZ, GX, GY, GZ. Defaults to "GZ"
                projection (bool, optional): Use projection. Defaults to False
                desc (str, optional): Description. Defaults to ""
                exclude_inner (bool, optional): Exclude inner element area. Defaults to False
                allow_polygon (bool, optional): Allow polygon type unit area. Defaults to False
                group (str, optional): Load group name. Defaults to ""
                id (int, optional): Floor load ID. Defaults to auto-generated
            """

            # Validate direction
            valid_dirs = ["LX", "LY", "LZ", "GX", "GY", "GZ"]
            if direction not in valid_dirs:
                direction = "GZ"

            # Validate distribution type
            if dist_type not in (1, 2, 3, 4):
                dist_type = 2

            # Check if load group exists, create if not
            if group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if group in a:
                    chk = 1
                if chk == 0:
                    Group.Load(group)

            self.FLOOR_TYPE_NAME = floor_type_name
            self.NODES = nodes
            self.DIST_TYPE = dist_type
            self.LOAD_ANGLE = load_angle
            self.SUB_BEAM_NUM = sub_beam_num
            self.SUB_BEAM_ANGLE = sub_beam_angle
            self.UNIT_SELF_WEIGHT = unit_self_weight
            self.DIR = direction
            self.PROJECTION = projection
            self.DESC = desc
            self.EXCLUDE_INNER = exclude_inner
            self.ALLOW_POLYGON = allow_polygon
            self.GROUP = group

            # ID management
            if id is None:
                if Load.Floor.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Load.Floor.ids) + 1
            else:
                self.ID = id

            Load.Floor.ids.append(self.ID)
            Load.Floor.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for fl in cls.data:
                json_data["Assign"][fl.ID] = {
                    "FLOOR_LOAD_TYPE_NAME": fl.FLOOR_TYPE_NAME,
                    "FLOOR_DIST_TYPE": fl.DIST_TYPE,
                    "LOAD_ANGLE": fl.LOAD_ANGLE,
                    "SUB_BEAM_NUM": fl.SUB_BEAM_NUM,
                    "SUB_BEAM_ANGLE": fl.SUB_BEAM_ANGLE,
                    "UNIT_SELF_WEIGHT": fl.UNIT_SELF_WEIGHT,
                    "DIR": fl.DIR,
                    "OPT_PROJECTION": fl.PROJECTION,
                    "DESC": fl.DESC,
                    "OPT_EXCLUDE_INNER_ELEM_AREA": fl.EXCLUDE_INNER,
                    "OPT_ALLOW_POLYGON_TYPE_UNIT_AREA": fl.ALLOW_POLYGON,
                    "GROUP_NAME": fl.GROUP,
                    "NODES": fl.NODES
                }
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/FBLA", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/FBLA")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/FBLA")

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
                for floor_id, floor_data in a.get('FBLA', {}).items():
                    Load.Floor(
                        floor_data.get('FLOOR_LOAD_TYPE_NAME'),
                        floor_data.get('NODES', []),
                        floor_data.get('FLOOR_DIST_TYPE', 2),
                        floor_data.get('LOAD_ANGLE', 0),
                        floor_data.get('SUB_BEAM_NUM', 0),
                        floor_data.get('SUB_BEAM_ANGLE', 0),
                        floor_data.get('UNIT_SELF_WEIGHT', 0),
                        floor_data.get('DIR', 'GZ'),
                        floor_data.get('OPT_PROJECTION', False),
                        floor_data.get('DESC', ''),
                        floor_data.get('OPT_EXCLUDE_INNER_ELEM_AREA', False),
                        floor_data.get('OPT_ALLOW_POLYGON_TYPE_UNIT_AREA', False),
                        floor_data.get('GROUP_NAME', ''),
                        int(floor_id)
                    )


    #--------------------------------  Pressure Load Type Definition  ------------------------------------------------------------

    class PressureType:
        """Defines pressure load types.
        Example: Load.PressureType("Plate_Pressure", "Plate/PlaneStress(Face)",
                                   [{"load_case": "DC", "load_type": "Uniform", "p1": -20}])
        """
        data = []
        ids = []

        def __init__(self, name: str, elem_type: str, items: list, desc: str = "", id=None):
            """
            Pressure load type definition constructor.

            Parameters:
                name (str): Pressure load type name (Required)
                elem_type (str): Element type (Required) - Options:
                    - "Plate/PlaneStress(Face)"
                    - "Plate/PlaneStress(Edge)"
                    - "Solid(Face)"
                    - "PlaneStrain(Edge)"
                    - "Axisymmetric(Edge)"
                    - "Wall(Edge)"
                items (list): List of dicts with keys:
                    - load_case (str): Load case name (Required)
                    - load_type (str): "Uniform" or "Linear" (Required)
                    - p1 (float): Load value P1 (Required)
                    - p2 (float, optional): Load value P2. Defaults to 0
                    - p3 (float, optional): Load value P3. Defaults to 0
                    - p4 (float, optional): Load value P4. Defaults to 0
                desc (str, optional): Description. Defaults to ""
                id (int, optional): Type ID. Defaults to auto-generated
            """

            # Validate load cases in items
            for item in items:
                chk = 0
                for lc in Load_Case.cases:
                    if item.get('load_case') in lc.NAME:
                        chk = 1
                if chk == 0:
                    Load_Case("D", item.get('load_case'))

            self.NAME = name
            self.ELEM_TYPE = elem_type
            self.DESC = desc
            self.ITEMS = items

            # ID management
            if id is None:
                if Load.PressureType.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Load.PressureType.ids) + 1
            else:
                self.ID = id

            Load.PressureType.ids.append(self.ID)
            Load.PressureType.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for pt in cls.data:
                item_list = []
                for item in pt.ITEMS:
                    item_list.append({
                        "LOADCASENAME": item.get('load_case'),
                        "LOADTYPE": item.get('load_type', 'Uniform'),
                        "LOAD_P1": item.get('p1', 0),
                        "LOAD_P2": item.get('p2', 0),
                        "LOAD_P3": item.get('p3', 0),
                        "LOAD_P4": item.get('p4', 0)
                    })

                json_data["Assign"][pt.ID] = {
                    "NAME": pt.NAME,
                    "DESC": pt.DESC,
                    "ELEM_TYPE": pt.ELEM_TYPE,
                    "PRESSURE_LOAD_ITEMS": item_list
                }
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/PSLT", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/PSLT")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/PSLT")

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
                for type_id, type_data in a.get('PSLT', {}).items():
                    items = []
                    for item in type_data.get('PRESSURE_LOAD_ITEMS', []):
                        items.append({
                            'load_case': item.get('LOADCASENAME'),
                            'load_type': item.get('LOADTYPE', 'Uniform'),
                            'p1': item.get('LOAD_P1', 0),
                            'p2': item.get('LOAD_P2', 0),
                            'p3': item.get('LOAD_P3', 0),
                            'p4': item.get('LOAD_P4', 0)
                        })
                    Load.PressureType(
                        type_data.get('NAME'),
                        type_data.get('ELEM_TYPE'),
                        items,
                        type_data.get('DESC', ''),
                        int(type_id)
                    )


    #--------------------------------  Pressure Load Assignment  ------------------------------------------------------------

    class Pressure:
        """Assigns pressure loads to elements.
        Example: Load.Pressure(116, "DC", "FACE", 1, forces=[-10, 0, 0, 0, 0])
        """
        data = []

        def __init__(self, element, load_case: str, face_edge_type: str, edge_face: int,
                     load_group: str = "", elem_type: str = "PLATE", direction: str = "NORMAL",
                     forces: list = None, edge_loads: list = None, vectors: list = None,
                     projection: bool = False, pslt_key: int = None, id=""):
            """
            Pressure load assignment constructor.

            Parameters:
                element (int): Element number (Required)
                load_case (str): Load case name (Required)
                face_edge_type (str): Load application type - "FACE", "EDGE", or "PRES" (Required)
                edge_face (int): Face/Edge number - Solid: 1-6, Plate/Plane: 1-4 (Required)
                load_group (str, optional): Load group name. Defaults to ""
                elem_type (str, optional): Element type - "PLATE", "SOLID", "PLANE". Defaults to "PLATE"
                direction (str, optional): Load direction - "NORMAL", "LX", "LY", "LZ",
                    "GX", "GY", "GZ", "VECTOR". Defaults to "NORMAL"
                forces (list, optional): Force values [PU, P1, P2, P3, P4] for FACE type. Defaults to None
                edge_loads (list, optional): Edge load values [EPU, EP1, EP2] for EDGE type. Defaults to None
                vectors (list, optional): Direction vector [X, Y, Z] if direction="VECTOR". Defaults to None
                projection (bool, optional): Use projection. Defaults to False
                pslt_key (int, optional): Pressure load type key. Defaults to None
                id (str, optional): Load ID. Defaults to auto-generated
            """

            # Check if load case exists, create if not
            chk = 0
            for i in Load_Case.cases:
                if load_case in i.NAME:
                    chk = 1
            if chk == 0:
                Load_Case("D", load_case)

            # Check if load group exists, create if not
            if load_group != "":
                chk = 0
                a = [v['NAME'] for v in Group.Load.json()["Assign"].values()]
                if load_group in a:
                    chk = 1
                if chk == 0:
                    Group.Load(load_group)

            # Validate face_edge_type
            if face_edge_type not in ("FACE", "EDGE", "PRES"):
                face_edge_type = "FACE"

            # Validate elem_type
            if elem_type not in ("PLATE", "SOLID", "PLANE"):
                elem_type = "PLATE"

            # Validate direction
            valid_dirs = ["NORMAL", "LX", "LY", "LZ", "GX", "GY", "GZ", "VECTOR"]
            if direction not in valid_dirs:
                direction = "NORMAL"

            # Default force/edge values
            if forces is None:
                forces = [0, 0, 0, 0, 0]
            forces = (forces + [0] * 5)[:5]

            if edge_loads is None:
                edge_loads = [0, 0, 0]
            edge_loads = (edge_loads + [0] * 3)[:3]

            if vectors is None:
                vectors = [0, 0, 0]

            self.ELEMENT = element
            self.LCN = load_case
            self.LDGR = load_group
            self.FACE_EDGE_TYPE = face_edge_type
            self.EDGE_FACE = edge_face
            self.ELEM_TYPE = elem_type
            self.DIR = direction
            self.FORCES = forces
            self.EDGE_LOADS = edge_loads
            self.VECTORS = vectors
            self.PROJECTION = projection
            self.PSLT_KEY = pslt_key

            if id == "":
                id = len(Load.Pressure.data) + 1
            self.ID = id

            Load.Pressure.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for i in cls.data:
                if i.ELEMENT not in list(json_data["Assign"].keys()):
                    json_data["Assign"][i.ELEMENT] = {"ITEMS": []}

                item_data = {
                    "ID": i.ID,
                    "LCNAME": i.LCN,
                    "GROUP_NAME": i.LDGR,
                    "CMD": "PRES",
                    "ELEM_TYPE": i.ELEM_TYPE,
                    "FACE_EDGE_TYPE": i.FACE_EDGE_TYPE,
                    "DIRECTION": i.DIR,
                    "OPT_PROJECTION": i.PROJECTION,
                    "EDGE_FACE": i.EDGE_FACE
                }

                # Add direction vector if needed
                if i.DIR == "VECTOR":
                    item_data["VECTORS"] = i.VECTORS

                # Add forces or edge loads based on type
                if i.FACE_EDGE_TYPE in ("FACE", "PRES"):
                    item_data["FORCES"] = i.FORCES
                elif i.FACE_EDGE_TYPE == "EDGE":
                    item_data["EDGE_LOADS"] = i.EDGE_LOADS

                # Add pressure load type key if specified
                if i.PSLT_KEY is not None:
                    item_data["PSLT_KEY"] = i.PSLT_KEY

                json_data["Assign"][i.ELEMENT]["ITEMS"].append(item_data)
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/PRES", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/PRES")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/PRES")

        @classmethod
        def clear(cls):
            cls.data = []

        @classmethod
        def sync(cls):
            cls.data = []
            a = cls.get()
            if a != {'message': ''}:
                for elem_key in a.get('PRES', {}).keys():
                    for item in a['PRES'][elem_key].get('ITEMS', []):
                        Load.Pressure(
                            int(elem_key),
                            item.get('LCNAME'),
                            item.get('FACE_EDGE_TYPE', 'FACE'),
                            item.get('EDGE_FACE', 1),
                            item.get('GROUP_NAME', ''),
                            item.get('ELEM_TYPE', 'PLATE'),
                            item.get('DIRECTION', 'NORMAL'),
                            item.get('FORCES'),
                            item.get('EDGE_LOADS'),
                            item.get('VECTORS'),
                            item.get('OPT_PROJECTION', False),
                            item.get('PSLT_KEY'),
                            item.get('ID', '')
                        )


    #--------------------------------  Response Spectrum Load Cases  ------------------------------------------------------------

    class ResponseSpectrum:
        """Creates response spectrum load cases and converts to JSON format.
        Example: Load.ResponseSpectrum("RS_X", ["RS_func"], scale=1, pmft=1, direction="XY")
        """
        data = []
        ids = []

        def __init__(self, name: str, func_names: list, scale: float = 1, pmft: float = 1,
                     direction: str = "XY", angle: float = 0, damping: bool = False,
                     interp: str = "LINEAR", desc: str = "", comb_type: str = "CQC",
                     add_sign: bool = False, sign_type: int = 0, select_modes: bool = False,
                     use_modes: list = None, correct_damping: bool = False,
                     damping_method: int = 1, dall: float = 0.05, damping_list: list = None,
                     coef_type: int = 1, mass_prop: bool = True, mass_coef: float = 0,
                     stiff_prop: bool = True, stiff_coef: float = 0, calc_type: int = 1,
                     fp1: float = 0, fp2: float = 0, dr1: float = 0.05, dr2: float = 0.05, id=None):
            """
            Response spectrum load case constructor.

            Parameters:
                name (str): Spectrum load case name (Required)
                func_names (list): List of spectrum function names (Required)
                scale (float, optional): Scale factor. Defaults to 1
                pmft (float, optional): Period modification factor. Defaults to 1
                direction (str, optional): Direction - "XY" or "Z". Defaults to "XY"
                angle (float, optional): Excitation angle. Defaults to 0
                damping (bool, optional): Apply damping method. Defaults to False
                interp (str, optional): Interpolation - "LINEAR" or "LOG". Defaults to "LINEAR"
                desc (str, optional): Description. Defaults to ""
                comb_type (str, optional): Modal combination - "SRSS", "CQC", "ABS", "Linear". Defaults to "CQC"
                add_sign (bool, optional): Add signs to results. Defaults to False
                sign_type (int, optional): Sign type - 0=Major Mode, 1=Absolute Max. Defaults to 0
                select_modes (bool, optional): Select mode shapes. Defaults to False
                use_modes (list, optional): List of dicts [{"use": True, "factor": 1}, ...]. Defaults to None
                correct_damping (bool, optional): Correction by damping ratio. Defaults to False
                damping_method (int, optional): 1=Modal, 2=Mass&Stiffness, 3=Strain Energy. Defaults to 1
                dall (float, optional): Damping ratio for all modes. Defaults to 0.05
                damping_list (list, optional): List of dicts [{"mode": 1, "damping": 0.05}, ...]. Defaults to None
                coef_type (int, optional): Coefficient type - 1=Direct, 2=Calc from Modal. Defaults to 1
                mass_prop (bool, optional): Mass proportional. Defaults to True
                mass_coef (float, optional): Mass coefficient. Defaults to 0
                stiff_prop (bool, optional): Stiffness proportional. Defaults to True
                stiff_coef (float, optional): Stiffness coefficient. Defaults to 0
                calc_type (int, optional): Calc method - 1=Frequency, 2=Period. Defaults to 1
                fp1 (float, optional): Frequency/Period mode 1. Defaults to 0
                fp2 (float, optional): Frequency/Period mode 2. Defaults to 0
                dr1 (float, optional): Damping ratio mode 1. Defaults to 0.05
                dr2 (float, optional): Damping ratio mode 2. Defaults to 0.05
                id (int, optional): Load case ID. Defaults to auto-generated
            """

            # Validate direction
            if direction not in ("XY", "Z"):
                direction = "XY"

            # Validate interpolation
            if interp not in ("LINEAR", "LOG"):
                interp = "LINEAR"

            # Validate combination type
            if comb_type not in ("SRSS", "CQC", "ABS", "Linear"):
                comb_type = "CQC"

            # Validate damping method
            if damping_method not in (1, 2, 3):
                damping_method = 1

            # Ensure func_names is a list
            if not isinstance(func_names, list):
                func_names = [func_names]

            self.NAME = name
            self.DESC = desc
            self.FUNC_NAMES = func_names
            self.SCALE = scale
            self.PMFT = pmft
            self.DIR = direction
            self.ANGLE = angle
            self.DAMPING = damping
            self.INTERP = interp
            self.COMB_TYPE = comb_type
            self.ADD_SIGN = add_sign
            self.SIGN_TYPE = sign_type
            self.SELECT_MODES = select_modes
            self.USE_MODES = use_modes if use_modes else []
            self.CORRECT_DAMPING = correct_damping
            self.DAMPING_METHOD = damping_method
            self.DALL = dall
            self.DAMPING_LIST = damping_list if damping_list else []
            self.COEF_TYPE = coef_type
            self.MASS_PROP = mass_prop
            self.MASS_COEF = mass_coef
            self.STIFF_PROP = stiff_prop
            self.STIFF_COEF = stiff_coef
            self.CALC_TYPE = calc_type
            self.FP1 = fp1
            self.FP2 = fp2
            self.DR1 = dr1
            self.DR2 = dr2

            # ID management
            if id is None:
                if Load.ResponseSpectrum.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Load.ResponseSpectrum.ids) + 1
            else:
                self.ID = id

            Load.ResponseSpectrum.ids.append(self.ID)
            Load.ResponseSpectrum.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for rs in cls.data:
                item_data = {
                    "NAME": rs.NAME,
                    "DESC": rs.DESC,
                    "DIR": rs.DIR,
                    "ANGLE": rs.ANGLE,
                    "SCALE": rs.SCALE,
                    "PMFT": rs.PMFT,
                    "bDAMP": rs.DAMPING,
                    "INTERP": rs.INTERP,
                    "COMTYPE": rs.COMB_TYPE,
                    "bADDSIGN": rs.ADD_SIGN,
                    "iSIGNTYPE": rs.SIGN_TYPE,
                    "bMODE": rs.SELECT_MODES,
                    "aFUNCNAME": rs.FUNC_NAMES
                }

                # Add use modes if specified
                if rs.USE_MODES:
                    item_data["aUSEMODE"] = [
                        {"bUSE": m.get("use", True), "MSFACTOR": m.get("factor", 1)}
                        for m in rs.USE_MODES
                    ]

                # Add damping correction
                item_data["bCDAMP"] = rs.CORRECT_DAMPING

                # Add damping method settings
                if rs.DAMPING:
                    item_data["iMDTYPE"] = rs.DAMPING_METHOD

                    if rs.DAMPING_METHOD == 1:  # Modal
                        item_data["DALL"] = rs.DALL
                        if rs.DAMPING_LIST:
                            item_data["aDAMPING"] = [
                                {"iMODE": d.get("mode"), "DAMPING": d.get("damping")}
                                for d in rs.DAMPING_LIST
                            ]

                    elif rs.DAMPING_METHOD == 2:  # Mass & Stiffness Proportional
                        item_data["iCOEF"] = rs.COEF_TYPE
                        item_data["bMASSP"] = rs.MASS_PROP
                        item_data["bSTIFFP"] = rs.STIFF_PROP

                        if rs.COEF_TYPE == 1:  # Direct Specification
                            if rs.MASS_PROP:
                                item_data["MASSC"] = rs.MASS_COEF
                            if rs.STIFF_PROP:
                                item_data["STIFFC"] = rs.STIFF_COEF
                        else:  # Calculate from Modal Damping
                            item_data["iCALC"] = rs.CALC_TYPE
                            item_data["FP1"] = rs.FP1
                            item_data["FP2"] = rs.FP2
                            item_data["DR1"] = rs.DR1
                            item_data["DR2"] = rs.DR2

                json_data["Assign"][rs.ID] = item_data
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/SPLC", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/SPLC")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/SPLC")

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
                for rs_id, rs_data in a.get('SPLC', {}).items():
                    # Parse use modes
                    use_modes = []
                    for mode in rs_data.get('aUSEMODE', []):
                        use_modes.append({
                            "use": mode.get("bUSE", True),
                            "factor": mode.get("MSFACTOR", 1)
                        })

                    # Parse damping list
                    damping_list = []
                    for damp in rs_data.get('aDAMPING', []):
                        damping_list.append({
                            "mode": damp.get("iMODE"),
                            "damping": damp.get("DAMPING")
                        })

                    Load.ResponseSpectrum(
                        rs_data.get('NAME'),
                        rs_data.get('aFUNCNAME', []),
                        rs_data.get('SCALE', 1),
                        rs_data.get('PMFT', 1),
                        rs_data.get('DIR', 'XY'),
                        rs_data.get('ANGLE', 0),
                        rs_data.get('bDAMP', False),
                        rs_data.get('INTERP', 'LINEAR'),
                        rs_data.get('DESC', ''),
                        rs_data.get('COMTYPE', 'CQC'),
                        rs_data.get('bADDSIGN', False),
                        rs_data.get('iSIGNTYPE', 0),
                        rs_data.get('bMODE', False),
                        use_modes if use_modes else None,
                        rs_data.get('bCDAMP', False),
                        rs_data.get('iMDTYPE', 1),
                        rs_data.get('DALL', 0.05),
                        damping_list if damping_list else None,
                        rs_data.get('iCOEF', 1),
                        rs_data.get('bMASSP', True),
                        rs_data.get('MASSC', 0),
                        rs_data.get('bSTIFFP', True),
                        rs_data.get('STIFFC', 0),
                        rs_data.get('iCALC', 1),
                        rs_data.get('FP1', 0),
                        rs_data.get('FP2', 0),
                        rs_data.get('DR1', 0.05),
                        rs_data.get('DR2', 0.05),
                        int(rs_id)
                    )


    #--------------------------------  Time History Load Cases  ------------------------------------------------------------

    class TimeHistory:
        """Creates time history load cases and converts to JSON format.
        Example: Load.TimeHistory("TH_01", 10, 0.01, analysis_type=1, analysis_method=1)
        """
        data = []
        ids = []

        def __init__(self, name: str, end_time: float, increment: float, output_step: int = 1,
                     analysis_type: int = 1, analysis_method: int = 1, th_type: int = 1,
                     geom_nonlin: int = 0, init_method: str = "ORDER", init_load: int = 0,
                     subsequent: bool = False, subseq_type: int = 0, lc_type: str = "ST",
                     case_name: str = "", keep_final: bool = False, cumulate_dva: bool = False,
                     damping_method: int = 1, dall: float = 0.05, damping_list: list = None,
                     coef_type: int = 1, mass_prop: bool = True, mass_coef: float = 0,
                     stiff_prop: bool = True, stiff_coef: float = 0, calc_type: int = 1,
                     fp1: float = 0, fp2: float = 0, dr1: float = 0.05, dr2: float = 0.05,
                     newmark_type: int = 1, gamma: float = 0.5, beta: float = 0.25,
                     perform_iter: bool = True, permit_conv: bool = False, min_step: float = 1e-05,
                     max_iter: int = 10, disp_norm: bool = True, disp_norm_val: float = 0.001,
                     force_norm: bool = False, force_norm_val: float = 0.001,
                     energy_norm: bool = False, energy_norm_val: float = 0.001,
                     damp_update: bool = False, runge_kutta: int = 0, tolerance: float = 1e-08,
                     line_search: bool = False, line_search_iter: int = 5, inc_steps: int = 1,
                     inc_method: int = 0, cumulate_hist: bool = False, scale_factor: float = 1,
                     disp_ctrl: int = 0, max_disp: float = 0.1, master_node: int = 0,
                     master_dir: int = 1, desc: str = "", id=None):
            """
            Time history load case constructor.

            Parameters:
                name (str): Time history load case name (Required)
                end_time (float): End time (Required)
                increment (float): Time increment (Required)
                output_step (int, optional): Output step increment. Defaults to 1
                analysis_type (int, optional): 1=Linear, 2=Nonlinear. Defaults to 1
                analysis_method (int, optional): 1=Modal, 2=Direct Integration, 3=Static. Defaults to 1
                th_type (int, optional): 1=Transient, 2=Periodic. Defaults to 1
                geom_nonlin (int, optional): 0=None, 1=Large Displacements. Defaults to 0
                init_method (str, optional): "ORDER" or "INIT". Defaults to "ORDER"
                init_load (int, optional): 0=Use Initial Load, 1=Not use. Defaults to 0
                subsequent (bool, optional): Subsequent to option. Defaults to False
                subseq_type (int, optional): 0=Load Case, 1=Initial Element Forces, 2=Initial Geom Forces. Defaults to 0
                lc_type (str, optional): "ST"=Static, "CS"=Construction, "TH"=Time History. Defaults to "ST"
                case_name (str, optional): Load case name for subsequent. Defaults to ""
                keep_final (bool, optional): Keep final step loads constant. Defaults to False
                cumulate_dva (bool, optional): Cumulate D/V/A results. Defaults to False
                damping_method (int, optional): 1=Modal, 2=Mass&Stiffness, 3=Strain Energy, 4=Element Mass&Stiffness. Defaults to 1
                dall (float, optional): Damping ratio for all modes. Defaults to 0.05
                damping_list (list, optional): List of dicts [{"mode": 1, "damping": 0.05}, ...]. Defaults to None
                coef_type (int, optional): 1=Direct Specification, 2=Calculate from Modal. Defaults to 1
                mass_prop (bool, optional): Mass proportional. Defaults to True
                mass_coef (float, optional): Mass coefficient. Defaults to 0
                stiff_prop (bool, optional): Stiffness proportional. Defaults to True
                stiff_coef (float, optional): Stiffness coefficient. Defaults to 0
                calc_type (int, optional): 1=Frequency, 2=Period. Defaults to 1
                fp1, fp2 (float, optional): Frequency/Period values. Defaults to 0
                dr1, dr2 (float, optional): Damping ratios. Defaults to 0.05
                newmark_type (int, optional): 1=Constant Accel, 2=Linear Accel, 3=User. Defaults to 1
                gamma, beta (float, optional): Newmark parameters. Defaults to 0.5, 0.25
                perform_iter (bool, optional): Perform iteration (Nonlinear). Defaults to True
                permit_conv (bool, optional): Permit convergence failure. Defaults to False
                min_step (float, optional): Minimum step size. Defaults to 1e-05
                max_iter (int, optional): Maximum iterations. Defaults to 10
                disp_norm (bool, optional): Displacement norm check. Defaults to True
                disp_norm_val (float, optional): Displacement norm value. Defaults to 0.001
                force_norm (bool, optional): Force norm check. Defaults to False
                force_norm_val (float, optional): Force norm value. Defaults to 0.001
                energy_norm (bool, optional): Energy norm check. Defaults to False
                energy_norm_val (float, optional): Energy norm value. Defaults to 0.001
                damp_update (bool, optional): Damping matrix update. Defaults to False
                runge_kutta (int, optional): 0=Fehlberg, 1=Cash-Karp. Defaults to 0
                tolerance (float, optional): Tolerance. Defaults to 1e-08
                line_search (bool, optional): Use line search. Defaults to False
                line_search_iter (int, optional): Line search iterations. Defaults to 5
                inc_steps (int, optional): Increment steps (Static). Defaults to 1
                inc_method (int, optional): 0=Load Control, 1=Displacement Control. Defaults to 0
                cumulate_hist (bool, optional): Cumulate load history. Defaults to False
                scale_factor (float, optional): Scale factor. Defaults to 1
                disp_ctrl (int, optional): 0=Global, 1=Master Node. Defaults to 0
                max_disp (float, optional): Maximum displacement. Defaults to 0.1
                master_node (int, optional): Master node number. Defaults to 0
                master_dir (int, optional): Master direction (1=DX, 2=DY, 3=DZ). Defaults to 1
                desc (str, optional): Description. Defaults to ""
                id (int, optional): Load case ID. Defaults to auto-generated
            """

            # Validate analysis type
            if analysis_type not in (1, 2):
                analysis_type = 1

            # Validate analysis method
            if analysis_method not in (1, 2, 3):
                analysis_method = 1

            # Validate th_type
            if th_type not in (1, 2):
                th_type = 1

            # Validate init_method
            if init_method not in ("ORDER", "INIT"):
                init_method = "ORDER"

            # Validate damping_method
            if damping_method not in (1, 2, 3, 4):
                damping_method = 1

            # Validate lc_type
            if lc_type not in ("ST", "CS", "TH"):
                lc_type = "ST"

            self.NAME = name
            self.DESC = desc
            self.END_TIME = end_time
            self.INCREMENT = increment
            self.OUTPUT_STEP = output_step
            self.ANALYSIS_TYPE = analysis_type
            self.ANALYSIS_METHOD = analysis_method
            self.TH_TYPE = th_type
            self.GEOM_NONLIN = geom_nonlin
            self.INIT_METHOD = init_method
            self.INIT_LOAD = init_load
            self.SUBSEQUENT = subsequent
            self.SUBSEQ_TYPE = subseq_type
            self.LC_TYPE = lc_type
            self.CASE_NAME = case_name
            self.KEEP_FINAL = keep_final
            self.CUMULATE_DVA = cumulate_dva
            self.DAMPING_METHOD = damping_method
            self.DALL = dall
            self.DAMPING_LIST = damping_list if damping_list else []
            self.COEF_TYPE = coef_type
            self.MASS_PROP = mass_prop
            self.MASS_COEF = mass_coef
            self.STIFF_PROP = stiff_prop
            self.STIFF_COEF = stiff_coef
            self.CALC_TYPE = calc_type
            self.FP1 = fp1
            self.FP2 = fp2
            self.DR1 = dr1
            self.DR2 = dr2
            self.NEWMARK_TYPE = newmark_type
            self.GAMMA = gamma
            self.BETA = beta
            self.PERFORM_ITER = perform_iter
            self.PERMIT_CONV = permit_conv
            self.MIN_STEP = min_step
            self.MAX_ITER = max_iter
            self.DISP_NORM = disp_norm
            self.DISP_NORM_VAL = disp_norm_val
            self.FORCE_NORM = force_norm
            self.FORCE_NORM_VAL = force_norm_val
            self.ENERGY_NORM = energy_norm
            self.ENERGY_NORM_VAL = energy_norm_val
            self.DAMP_UPDATE = damp_update
            self.RUNGE_KUTTA = runge_kutta
            self.TOLERANCE = tolerance
            self.LINE_SEARCH = line_search
            self.LINE_SEARCH_ITER = line_search_iter
            self.INC_STEPS = inc_steps
            self.INC_METHOD = inc_method
            self.CUMULATE_HIST = cumulate_hist
            self.SCALE_FACTOR = scale_factor
            self.DISP_CTRL = disp_ctrl
            self.MAX_DISP = max_disp
            self.MASTER_NODE = master_node
            self.MASTER_DIR = master_dir

            # ID management
            if id is None:
                if Load.TimeHistory.ids == []:
                    self.ID = 1
                else:
                    self.ID = max(Load.TimeHistory.ids) + 1
            else:
                self.ID = id

            Load.TimeHistory.ids.append(self.ID)
            Load.TimeHistory.data.append(self)

        @classmethod
        def json(cls):
            json_data = {"Assign": {}}
            for th in cls.data:
                # Build COMMON object
                common = {
                    "NAME": th.NAME,
                    "DESC": th.DESC,
                    "iATYPE": th.ANALYSIS_TYPE,
                    "iAMETHOD": th.ANALYSIS_METHOD,
                    "iTHTYPE": th.TH_TYPE,
                    "iGEOM": th.GEOM_NONLIN,
                    "iOUT": th.OUTPUT_STEP,
                    "INITMETHOD": th.INIT_METHOD,
                    "iMDTYPE": th.DAMPING_METHOD
                }

                # Add time parameters based on analysis method
                if th.ANALYSIS_METHOD != 3:  # Not Static
                    common["ENDTIME"] = th.END_TIME
                    common["INC"] = th.INCREMENT
                else:  # Static
                    common["iISTEP"] = th.INC_STEPS

                # Add initial load settings
                if th.INIT_METHOD == "INIT":
                    common["INITLOAD"] = th.INIT_LOAD
                    common["bKEEP"] = th.KEEP_FINAL
                    common["bDVA"] = th.CUMULATE_DVA
                else:  # ORDER
                    common["INITLOAD"] = 0
                    common["bSUBSEQ"] = th.SUBSEQUENT
                    if th.SUBSEQUENT:
                        common["SUBSEQ"] = th.SUBSEQ_TYPE
                        if th.SUBSEQ_TYPE == 0:  # Load Case
                            common["LCTYPE"] = th.LC_TYPE
                            common["CASE"] = th.CASE_NAME
                            if th.LC_TYPE == "TH":
                                common["bKEEP"] = th.KEEP_FINAL
                                common["bDVA"] = th.CUMULATE_DVA

                item_data = {"COMMON": common}

                # Add damping settings based on method
                if th.DAMPING_METHOD == 1:  # Modal
                    item_data["DALL"] = th.DALL
                    if th.DAMPING_LIST:
                        item_data["aDAMP"] = [
                            {"iMODE": d.get("mode"), "DAMPING": d.get("damping")}
                            for d in th.DAMPING_LIST
                        ]

                elif th.DAMPING_METHOD == 2:  # Mass & Stiffness Proportional
                    item_data["iCOEF"] = th.COEF_TYPE
                    item_data["bMASSP"] = th.MASS_PROP
                    item_data["bSTIFFP"] = th.STIFF_PROP

                    if th.COEF_TYPE == 1:  # Direct Specification
                        if th.MASS_PROP:
                            item_data["MASSC"] = th.MASS_COEF
                        if th.STIFF_PROP:
                            item_data["STIFFC"] = th.STIFF_COEF
                    else:  # Calculate from Modal Damping
                        item_data["iCALC"] = th.CALC_TYPE
                        item_data["FP1"] = th.FP1
                        item_data["DR1"] = th.DR1
                        item_data["FP2"] = th.FP2
                        item_data["DR2"] = th.DR2

                # Add Newmark method settings for Direct Integration
                if th.ANALYSIS_METHOD == 2:  # Direct Integration
                    item_data["iNMM"] = th.NEWMARK_TYPE
                    if th.NEWMARK_TYPE == 3:  # User Input
                        item_data["GAMMA"] = th.GAMMA
                        item_data["BETA"] = th.BETA

                # Add nonlinear iteration settings
                if th.ANALYSIS_TYPE == 2:  # Nonlinear
                    item_data["bITER"] = th.PERFORM_ITER
                    item_data["iMAXITER"] = th.MAX_ITER
                    item_data["bDN"] = th.DISP_NORM
                    if th.DISP_NORM:
                        item_data["DN"] = th.DISP_NORM_VAL
                    item_data["bFN"] = th.FORCE_NORM
                    if th.FORCE_NORM:
                        item_data["FN"] = th.FORCE_NORM_VAL
                    item_data["DMUPDATE"] = th.DAMP_UPDATE
                    item_data["iRKM"] = th.RUNGE_KUTTA
                    item_data["dTOL"] = th.TOLERANCE
                    item_data["bULSM"] = th.LINE_SEARCH
                    item_data["ULSM"] = th.LINE_SEARCH_ITER

                    if th.ANALYSIS_METHOD == 1:  # Modal Nonlinear
                        item_data["MINSSS"] = th.MIN_STEP

                    elif th.ANALYSIS_METHOD == 2:  # Direct Integration Nonlinear
                        item_data["bCONV"] = th.PERMIT_CONV
                        item_data["MINSSS"] = th.MIN_STEP
                        item_data["bEN"] = th.ENERGY_NORM
                        if th.ENERGY_NORM:
                            item_data["EN"] = th.ENERGY_NORM_VAL

                    elif th.ANALYSIS_METHOD == 3:  # Static Nonlinear
                        item_data["bCONV"] = th.PERMIT_CONV
                        item_data["iMSTEP"] = th.INC_STEPS
                        item_data["bEN"] = th.ENERGY_NORM
                        if th.ENERGY_NORM:
                            item_data["EN"] = th.ENERGY_NORM_VAL
                        item_data["iINCCTRL"] = th.INC_METHOD
                        item_data["bCUMULATE"] = th.CUMULATE_HIST

                        if th.INC_METHOD == 0:  # Load Control
                            item_data["SCALE"] = th.SCALE_FACTOR
                        else:  # Displacement Control
                            item_data["iCTRL"] = th.DISP_CTRL
                            item_data["TINC"] = th.MAX_DISP
                            if th.DISP_CTRL == 1:  # Master Node Control
                                item_data["MNODE"] = th.MASTER_NODE
                                item_data["MDIR"] = th.MASTER_DIR

                json_data["Assign"][th.ID] = item_data
            return json_data

        @classmethod
        def create(cls):
            MidasAPI("PUT", "/db/THIS", cls.json())

        @classmethod
        def get(cls):
            return MidasAPI("GET", "/db/THIS")

        @classmethod
        def delete(cls):
            cls.clear()
            return MidasAPI("DELETE", "/db/THIS")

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
                for th_id, th_data in a.get('THIS', {}).items():
                    common = th_data.get('COMMON', {})

                    # Parse damping list
                    damping_list = []
                    for damp in th_data.get('aDAMP', []):
                        damping_list.append({
                            "mode": damp.get("iMODE"),
                            "damping": damp.get("DAMPING")
                        })

                    Load.TimeHistory(
                        common.get('NAME', ''),
                        common.get('ENDTIME', 1),
                        common.get('INC', 0.01),
                        common.get('iOUT', 1),
                        common.get('iATYPE', 1),
                        common.get('iAMETHOD', 1),
                        common.get('iTHTYPE', 1),
                        common.get('iGEOM', 0),
                        common.get('INITMETHOD', 'ORDER'),
                        common.get('INITLOAD', 0),
                        common.get('bSUBSEQ', False),
                        common.get('SUBSEQ', 0),
                        common.get('LCTYPE', 'ST'),
                        common.get('CASE', ''),
                        common.get('bKEEP', False),
                        common.get('bDVA', False),
                        common.get('iMDTYPE', 1),
                        th_data.get('DALL', 0.05),
                        damping_list if damping_list else None,
                        th_data.get('iCOEF', 1),
                        th_data.get('bMASSP', True),
                        th_data.get('MASSC', 0),
                        th_data.get('bSTIFFP', True),
                        th_data.get('STIFFC', 0),
                        th_data.get('iCALC', 1),
                        th_data.get('FP1', 0),
                        th_data.get('FP2', 0),
                        th_data.get('DR1', 0.05),
                        th_data.get('DR2', 0.05),
                        th_data.get('iNMM', 1),
                        th_data.get('GAMMA', 0.5),
                        th_data.get('BETA', 0.25),
                        th_data.get('bITER', True),
                        th_data.get('bCONV', False),
                        th_data.get('MINSSS', 1e-05),
                        th_data.get('iMAXITER', 10),
                        th_data.get('bDN', True),
                        th_data.get('DN', 0.001),
                        th_data.get('bFN', False),
                        th_data.get('FN', 0.001),
                        th_data.get('bEN', False),
                        th_data.get('EN', 0.001),
                        th_data.get('DMUPDATE', False),
                        th_data.get('iRKM', 0),
                        th_data.get('dTOL', 1e-08),
                        th_data.get('bULSM', False),
                        th_data.get('ULSM', 5),
                        common.get('iISTEP', 1),
                        th_data.get('iINCCTRL', 0),
                        th_data.get('bCUMULATE', False),
                        th_data.get('SCALE', 1),
                        th_data.get('iCTRL', 0),
                        th_data.get('TINC', 0.1),
                        th_data.get('MNODE', 0),
                        th_data.get('MDIR', 1),
                        common.get('DESC', ''),
                        int(th_id)
                    )
