contract CrowdsaleBase {
  uint public saleStartTime;   
  bool public isFinalized;      
  enum SaleState{ PreFunding, Failure, Finalized }   

   
  function getState() public constant returns (SaleState) {
    if(isFinalized) return SaleState.Finalized;
    else if (block.timestamp < saleStartTime) return SaleState.PreFunding;
    else return SaleState.Failure;
  }
}