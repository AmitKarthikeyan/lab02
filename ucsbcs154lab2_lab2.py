import pyrtl

### DECLARE WIRE VECTORS, INPUT, MEMBLOCK ###
instr = pyrtl.Input(bitwidth=32, name='instr')
op = pyrtl.WireVector(bitwidth=6, name='op')
rs = pyrtl.WireVector(bitwidth=5, name='rs')
rt = pyrtl.WireVector(bitwidth=5, name='rt')
rd = pyrtl.WireVector(bitwidth=5, name='rd')
shamt = pyrtl.WireVector(bitwidth=5, name='shamt')
funct = pyrtl.WireVector(bitwidth=6, name='funct')

rs_data = pyrtl.WireVector(bitwidth=32, name='rs_data')
rt_data = pyrtl.WireVector(bitwidth=32, name='rt_data')

alu_out = pyrtl.WireVector(bitwidth=32, name='alu_out')
rf_write_enable = pyrtl.WireVector(bitwidth=1, name='rf_write_enable')

rf = pyrtl.MemBlock(bitwidth=32, addrwidth=5, name='rf', max_read_ports=2, max_write_ports=1)
### DECODE INSTRUCTION AND RETRIEVE RF DATA ###
op <<= instr[26:32]
rs <<= instr[21:26]
rt <<= instr[16:21]
rd <<= instr[11:16]
shamt <<= instr[6:11]
funct <<= instr[0:6]

rs_data <<= rf[rs]
rt_data <<= rf[rt]

### ADD ALU LOGIC HERE ###
with pyrtl.conditional_assignment:
    with op == 0:
        rf_write_enable |= 1
        with funct == 32:
            alu_out |= rs_data + rt_data
        with funct == 34:
            alu_out |= rs_data - rt_data
        with funct == 36:
            alu_out |= rs_data & rt_data
        with funct == 37:
            alu_out |= rs_data | rt_data
        with funct == 38:
            alu_out |= rs_data ^ rt_data
        with funct == 0:
            alu_out |= pyrtl.shift_left_logical(rt_data, shamt)
        with funct == 2:
            alu_out |= pyrtl.shift_right_logical(rt_data, shamt)
        with funct == 3:
            alu_out |= pyrtl.shift_right_arithmetic(rt_data, shamt)

        with funct == 42:
            alu_out |= pyrtl.select(
                pyrtl.signed_lt(rs_data, rt_data),
                pyrtl.Const(1, bitwidth=32),
                pyrtl.Const(0, bitwidth=32)
            )

        with pyrtl.otherwise:
            alu_out |= 0

    with pyrtl.otherwise:
        rf_write_enable |= 0
        alu_out |= 0

### WRITEBACK ###

rf[rd] <<= pyrtl.MemBlock.EnabledWrite(alu_out, rf_write_enable & (rd != 0))