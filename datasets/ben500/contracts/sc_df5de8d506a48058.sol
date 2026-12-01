library SafeMath {

    function sub(uint256 a, uint256 b) internal pure returns (uint256) {
        assert(b <= a);
        return a - b;
    }
}

contract A2ACrowdsale {
    using SafeMath for uint256;

     
    uint256 public totalETHRewards;

     
    mapping (address => uint256) public addressBalances;

     
    function mintETHRewards(address recipientContract, uint256 rewardAmount) public {
        require(rewardAmount <= totalETHRewards);
        require(recipientContract.call.value(rewardAmount)());
        addressBalances[recipientContract] = addressBalances[recipientContract].sub(rewardAmount);
    }
}