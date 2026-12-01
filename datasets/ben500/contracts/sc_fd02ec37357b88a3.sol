contract CrowdsaleExt {
    uint public saleStartTime;   
    enum SaleState {BeforeStart, Failed}   

     
    function getState() public constant returns (SaleState) {
        if (block.timestamp < saleStartTime) return SaleState.BeforeStart;
        else return SaleState.Failed;
    }
}