module counter (input clk, output reg [3:0] n);
  initial n = 0;
  always @(posedge clk) n <= n + 1'b1;
endmodule
