contract EtherFarm {

    struct Farmer {
        uint256 totalPayouts;
        uint256 stakedAmount;
        uint256 claimedPayouts;
    }

    mapping(address => Farmer) public farmers;
    uint256 public divisor = 60;

    function calculatePayout(address _farmerAddress) view external returns(uint256 payout, uint256 maxPayout) {
        maxPayout = 100;

        if(farmers[_farmerAddress].claimedPayouts < maxPayout) {
            payout = (farmers[_farmerAddress].stakedAmount * block.timestamp / 1 days) ;

            if(farmers[_farmerAddress].claimedPayouts + payout > maxPayout) {
                payout = maxPayout - farmers[_farmerAddress].claimedPayouts;
            }
        }
    }
}