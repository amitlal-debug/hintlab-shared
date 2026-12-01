interface FoMo3DlongInterface {
  function getBuyPrice() external view returns(uint256);
  function getTimeLeft() external view returns(uint256);
}

contract PwnFoMo3D {

    FoMo3DlongInterface private fomo3dGame;

     
    function attemptPurchase() external {
        if (fomo3dGame.getTimeLeft() > 50) { revert("Too early to buy"); }
        address(fomo3dGame).call.value(fomo3dGame.getBuyPrice())("");
    }
}