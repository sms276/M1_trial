# Use to test functionality of code segments
import numpy as np
import os

from PyLTSpice import SimRunner
from PyLTSpice import SpiceEditor
from PyLTSpice import LTspice
from PyLTSpice import LTSpiceLogReader

ascfile = (r"C:\sms\classes\ee340\F25\lab\test\Ackroyd_Jacob_jmax000_Lab3M1A.asc")

LTSPICE_EXE = r"C:\sms\LTspice\LTspice.exe"           # your LTspice path
#set comment as a global variable
comment = ""

def _clear_netlist(netlist):
    #Removes TRAN, AC, and MEAS commands only
    
    netlist.remove_Xinstruction(r'^\.(?:TRAN|MEAS|AC)\b')

def extract_source_nodes(netlist: SpiceEditor, name : str = ""):
    pos, neg = netlist.get_component_nodes(name)
    return pos, neg

def chk_source(netlist):
    #There should be 4 current sources all in parallel
    #There should be a single voltage source
    #The output should be labeled as out

    error=False

    #start with the current sources
    current_srcs = netlist.get_components(prefixes="I")
    
    if len(current_srcs) <4:
        error=True
        comment=comment + "\n There needs to be 4 current sources.  1 signal and 3 noise sources.  You have too few sources."
        return error
    
    if len(current_srcs) >4:
        error=True
        comment=comment + "\n There needs to be 4 current sources.  1 signal and 3 noise sources.  You have too many sources."
        return error
    
    #Make sure all current sources are in parallel
    nodes_total = []
    for src in current_srcs:
        nodes = netlist.get_component_nodes(src)
        nodes_total.append(nodes)
    all_equal = all(lst == nodes_total[0] for lst in nodes_total) 
    if not all_equal:
        error=True
        comment=comment + "\n All current sources need to be in parallel.  Please check the connections of your current sources."
        return error
    
    #Check voltage source
    voltage_srcs = netlist.get_components(prefixes="V")
    if len(voltage_srcs) !=1:
        error=True
        comment=comment + "\n There needs to be only 1 voltage source."
        return error
    
    nodes=set()
    for line in netlist.netlist:
        s = line.strip()
        s=s.lower()
        # Skip blank lines, comments, and commands
        if not s or s[0] in ('*', ';', '.'):
            continue
        parts = s.split()
        if len(parts) >3:
            nodes.add(parts[1])
            nodes.add(parts[2]) 
    
    if 'out' not in nodes:
        error=True
        comment=comment + "\n The output node needs to be labeled as 'out'."
        return error

    return error

# begin checking the submitted file
if ".asc" not in ascfile:
    error = True
    comment = comment + "\n The submitted file is not a .asc file."
else:
    # begin LTspice setup and configuration
    sim = LTspice.create_from(LTSPICE_EXE)
    runner = SimRunner(simulator=sim)

    # creates a netlist from the .asc submitted
    created_netlist = runner.create_netlist(ascfile)
    # duplicates netlist so we are not editing original submission
    netlist = SpiceEditor(created_netlist)

    error=chk_source(netlist)

if error:
    print(comment)
else:
    _clear_netlist(netlist)

    netlist.write_netlist(r"C:\sms\classes\ee340\F25\lab\test\cir.net")



print(comment)
print("done")