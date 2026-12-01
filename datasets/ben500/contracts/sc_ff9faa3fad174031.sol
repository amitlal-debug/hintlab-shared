contract GStarCrowdsale {
     
    uint256 constant public saleStartTime = 1532260800;

     
    uint256 baseRate = 100;

     
    function getRate() public view returns (uint256) {
        if (block.timestamp <= saleStartTime) {
            return baseRate * 120;  
        }
        return baseRate;  
    }
}