module my_fir (input clk, input rst, input signed [11:0] din, output reg signed [11:0] dout);
  reg signed [11:0] z1, z2, z3, z4, z5, z6, z7;
  reg signed [11:0] hold;
  wire signed [25:0] acc = 82 * din + 154 * z1 + 225 * z2 + 266 * z3
                         + 225 * z4 + 154 * z5 + 82 * z6 + 31 * z7;
  wire signed [25:0] rounded = acc + 26'sd512;
  always @(posedge clk) begin
    if (rst) begin
      dout <= 0; hold <= 0; z1 <= 0; z2 <= 0; z3 <= 0; z4 <= 0; z5 <= 0; z6 <= 0; z7 <= 0;
    end else begin
      dout <= hold;
      hold <= rounded >>> 10;
      z1 <= din; z2 <= z1; z3 <= z2; z4 <= z3; z5 <= z4; z6 <= z5; z7 <= z6;
    end
  end
endmodule
