module tb;
  reg clk = 1;
  wire [3:0] n;
  counter dut (clk, n);
  always #5 clk = ~clk;
  always #1 if ($time <= 64) $display("TRACE %0d %0d", $time, n);
  initial begin
    #62;
    if (n == 6) $display("COUNTER OK: 6 rising edges by time 62");
    else $display("COUNTER FAIL: counted %0d, want 6", n);
    $finish;
  end
endmodule
