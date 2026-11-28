import nuke

nuke.menu("Nodes").addCommand("R52/Controlled Glow", lambda: nuke.createNode("ControlledGlow"))
