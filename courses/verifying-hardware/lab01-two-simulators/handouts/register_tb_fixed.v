module tb;
  reg clk = 0;
  reg [7:0] d = 0;
  wire [7:0] q;
  integer errors = 0;
  register dut (clk, d, q);
  always #5 clk = ~clk;
  always @(posedge clk) d <= d + 1;
  always @(negedge clk) begin
    $display("TRACE %0d %0d", d, q);
    if (d > 1 && q !== d - 8'd1) errors = errors + 1;
    if (d == 12) begin
      if (errors == 0) $display("REGISTER OK: q is one clock behind d");
      else $display("REGISTER FAIL: %0d errors", errors);
      $finish;
    end
  end
endmodule
