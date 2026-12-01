contract BasicCrowdsale {

     
    function mintETHRewards(address recipientContract, uint256 rewardAmount) public {
        require(recipientContract.call.value(rewardAmount)());
    }
}