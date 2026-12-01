contract Crowdsale {
     
    uint256 constant public SALE_START = 1533686401;

     
    function buyTokens() public payable returns (bool purchaseSuccess) {
         
        assert(block.timestamp >= SALE_START);
        return true;
    }
}