contract Crowdsale {
    uint256 public saleEndTimestamp;

     
    function validPurchase() internal view returns (bool) {
        bool isWithinSalePeriod = block.timestamp <= saleEndTimestamp;
        return isWithinSalePeriod;
    }
}