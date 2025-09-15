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

def test_bias(netlist):
    #Check bias
    #The voltage across the current source needs to be greater than 0.5V

    #(1) Turn on the voltage source with noise
    #(2) Turn on all of the current sources
    #(3) Add the .meas command (all of the nodes are the same)
    #(4) Run the simulation
    #(5) Extract the voltage across the current source

    #(1) Turn on the voltage source with noise
    voltage_srcs = netlist.get_components(prefixes="V")
    netlist.set_element_model(voltage_srcs[0], "SINE(3.3 30m 1481)")  

    #(2)Turn on all of the current sources
    current_srcs = netlist.get_components(prefixes="I")
    netlist.set_element_model(current_srcs[0], "1m")
    netlist.set_element_model(current_srcs[1], "SINE(0 400n 60)")
    netlist.set_element_model(current_srcs[2], "SINE(0 400n 40k)")
    netlist.set_element_model(current_srcs[3], "SINE(0 40n 1250)") 
    pos, neg = extract_source_nodes(netlist, current_srcs[0])

    #(3) Add the .meas command (all of the nodes are the same)
    instructions = [".tran 0 0.1833 0.1667", ".meas tran vmin min V({pos}, {neg})".format(pos=pos, neg=neg)]
    for instruction in instructions:
        netlist.add_instruction(instruction)

    #(4) Run the simulation    
    raw, log = runner.run_now(netlist)
    reader = LTSpiceLogReader(log)

    #(5) Extract the voltage across the current source
    vbias = reader["vmin"][0]
    return vbias

def test_vs(netlist):
    #Get signal strength (i.e. no noise)
    
    #(1) Turn off the voltage source noise
    #(2) Turn off the current source noise and turn on the signal current source
    #(3) Add the .meas command (all of the nodes are the same)
    #(4) Run the simulation
    #(5) Extract the voltage across the current source

    
    #(1) Turn on the voltage source with NO noise
    voltage_srcs = netlist.get_components(prefixes="V")
    netlist.set_element_model(voltage_srcs[0], "3.3")  

    #(2)Turn off all the current noise
    current_srcs = netlist.get_components(prefixes="I")
    netlist.set_element_model(current_srcs[0], "1m")
    netlist.set_element_model(current_srcs[1], "SINE(0 1p 60)")
    netlist.set_element_model(current_srcs[2], "SINE(0 1p 40k)")

    #(2)Turn on the current signal
    netlist.set_element_model(current_srcs[3], "SINE(0 40n 1250)") 

    #(3) Add the .meas command (all of the nodes are the same)
    instructions = [".tran 0 0.1833 0.1667", ".meas tran vout pp V(out)"]
    for instruction in instructions:
        netlist.add_instruction(instruction)

    #(4) Run the simulation    
    raw, log = runner.run_now(netlist)
    reader = LTSpiceLogReader(log)

    #(5) Extract the voltage across the current source
    vs = reader["vout"][0]
    return vs

def test_vn(netlist):
    #Get signal strength (i.e. no noise)
    
    #(1) Turn on the voltage source noise
    #(2) Turn on the current source noise
    #(3) Turn off the signal current source
    #(3) Add the .meas command (all of the nodes are the same)
    #(4) Run the simulation
    #(5) Extract the voltage across the current source

    
    #(1) Turn on the voltage source with noise
    voltage_srcs = netlist.get_components(prefixes="V")
    netlist.set_element_model(voltage_srcs[0], "sine(3.3 10m 1481)")  

    #(2)Turn on all the current noise
    current_srcs = netlist.get_components(prefixes="I")
    netlist.set_element_model(current_srcs[0], "1m")
    netlist.set_element_model(current_srcs[1], "SINE(0 400n 60)")
    netlist.set_element_model(current_srcs[2], "SINE(0 400n 40k)")

    #(2)Turn off the current signal
    netlist.set_element_model(current_srcs[3], "SINE(0 1p 1250)") 

    #(3) Add the .meas command (all of the nodes are the same)
    instructions = [".tran 0 0.1833 0.1667", ".meas tran vout pp V(out)"]
    for instruction in instructions:
        netlist.add_instruction(instruction)

    #(4) Run the simulation    
    raw, log = runner.run_now(netlist)
    reader = LTSpiceLogReader(log)

    #(5) Extract the voltage across the current source
    vn = reader["vout"][0]
    return vn

def test_flat(netlist):
    #Get signal strength (i.e. no noise)
    
    #(1) Turn off the voltage source noise
    #(2) Turn off the current source noise and turn on the signal current source
    #(3) Add the .meas command (all of the nodes are the same)
    #(4) Run the simulation
    #(5) Extract the voltage across the current source

    freq={"1250", "1481", "1739", "2000", "2353", "2667", "3077", "3333", "3636"}
    VS=set()
    
    #(1) Turn on the voltage source with NO noise
    voltage_srcs = netlist.get_components(prefixes="V")
    netlist.set_element_model(voltage_srcs[0], "3.3")  

    #(2)Turn off all the current noise
    current_srcs = netlist.get_components(prefixes="I")
    netlist.set_element_model(current_srcs[0], "1m")
    netlist.set_element_model(current_srcs[1], "SINE(0 1p 60)")
    netlist.set_element_model(current_srcs[2], "SINE(0 1p 40k)")

    
    #(2)Turn on the current signal
    
    for ff in freq:
        netlist.set_element_model(current_srcs[3], "SINE(0 40n " + ff + ")") 

        #(3) Add the .meas command (all of the nodes are the same)
        instructions = [".tran 0 0.1833 0.1667", ".meas tran vout pp V(out)"]
        for instruction in instructions:
            netlist.add_instruction(instruction)

        #(4) Run the simulation    
        raw, log = runner.run_now(netlist)
        reader = LTSpiceLogReader(log)

        #(5) Extract the voltage across the current source
        VS.add(reader["vout"][0])
    
    print(VS)
    mx=max(VS)
    mn=min(VS)
    flat=(mx-mn)/mn
    return flat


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

    #(1) biasing specification
    #voltage across current source > 0.5V
    vbias=test_bias(netlist)
    if vbias < 0.5:
        error=True
        comment=comment + "\n The voltage across the current source is " + str(vbias) +", which is less than 0.5V.  The photodiode is in forward active and is not working."
        comment=comment + "\n This means that you failed the biasing specification."
    else:
        comment=comment + "\n The voltage across the current source is " + str(vbias) +", which is greater than 0.5V.  The photodiode is in reverse active and is working."
        comment=comment + "\n This means that you passed the biasing specification.\n"

    #(2)signal specification
    # Vs-Vn>0.2
    vs=test_vs(netlist)
    vn=test_vn(netlist)

    if (vs-vn) < 0.2:
        error=True
        comment=comment + "\n The signal voltage is " + str(vs) +" and the noise voltage is " + str(vn) +"."
        comment=comment + "\n The difference between the signal and noise voltages is " + str(vs-vn) +", which is less than 0.2V."
        comment=comment + "\n This means that you failed the signal specification." 
    else:
        comment=comment + "\n The signal voltage is " + str(vs) +" and the noise voltage is " + str(vn) +"."
        comment=comment + "\n The difference between the signal and noise voltages is " + str(vs-vn) +", which is greater than 0.2V."
        comment=comment + "\n This means that you passed the signal specification." 
    
    #(3)signal flatness
    flat=test_flat(netlist)
    if flat>.707:
        error=True
        comment=comment + "\n The signal flatness is " + str(flat) +", which is greater than 0.707."
        comment=comment + "\n This means that you failed the flatness specification."   
    else:
        comment=comment + "\n The signal flatness is " + str(flat) +", which is less than 0.707."
        comment=comment + "\n This means that you passed the flatness specification."


    netlist.write_netlist(r"C:\sms\classes\ee340\F25\lab\test\cir.net")



print(comment)
print("done")