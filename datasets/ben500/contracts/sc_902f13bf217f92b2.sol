contract CrowdsaleBase {
  uint public saleStartTime;   
  bool public isFinalized;     
  enum SaleState{ BeforeStart, Failed, Completed }   

   
  function getState() public constant returns (SaleState) {
    if(isFinalized) return SaleState.Completed;
    else if (block.timestamp < saleStartTime) return SaleState.BeforeStart;
    else return SaleState.Failed;
  }
}